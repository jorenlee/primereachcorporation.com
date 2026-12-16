import { randomBytes, createHash, timingSafeEqual } from 'node:crypto'
import { createError, getCookie, getRequestURL, setHeader, useSession, type H3Event } from 'h3'

export type PrimeUser = { id: string; name: string; email: string; picture: string }
export type PendingLogin = { state: string; verifier: string; createdAt: number; redirectUri: string }
const sessionName = 'prime_reach_session'

export function authConfig(event: H3Event) {
  const config = useRuntimeConfig(event)
  return {
    clientId: String(config.googleClientId || ''),
    clientSecret: String(config.googleClientSecret || ''),
    secret: String(config.authSecret || ''),
    origin: String(config.authOrigin || ''),
  }
}

export function configured(config: ReturnType<typeof authConfig>) {
  return Boolean(config.clientId && config.clientSecret && config.secret.length >= 32)
}

export function authOrigin(event: H3Event) {
  const config = authConfig(event)
  const origin = new URL(config.origin || getRequestURL(event).origin)
  if (!['http:', 'https:'].includes(origin.protocol) || origin.username || origin.password) {
    throw createError({ statusCode: 503, statusMessage: 'Invalid authentication origin' })
  }
  return origin.origin
}

function sessionConfig(event: H3Event, name: string, maxAge: number) {
  const config = authConfig(event)
  if (!configured(config)) throw createError({ statusCode: 503, statusMessage: 'Google sign-in is not configured' })
  setHeader(event, 'Cache-Control', 'private, no-store')
  return {
    name,
    password: config.secret,
    maxAge,
    sessionHeader: false as const,
    cookie: { httpOnly: true, secure: authOrigin(event).startsWith('https:'), sameSite: 'lax' as const, path: '/' },
  }
}

export async function appSession(event: H3Event) {
  return useSession<{ user?: PrimeUser }>(event, sessionConfig(event, sessionName, 60 * 60 * 24 * 7))
}

export async function loginSession(event: H3Event) {
  return useSession<{ pending?: PendingLogin }>(event, sessionConfig(event, 'prime_reach_login', 600))
}

export async function authenticatedUser(event: H3Event) {
  if (!configured(authConfig(event)) || !getCookie(event, sessionName)) return null
  const session = await appSession(event)
  const user = session.data.user
  return user?.id && user?.email ? user : null
}

export function newLogin(redirectUri: string): PendingLogin {
  return { state: randomBytes(32).toString('base64url'), verifier: randomBytes(48).toString('base64url'), createdAt: Date.now(), redirectUri }
}

export function codeChallenge(verifier: string) {
  return createHash('sha256').update(verifier).digest('base64url')
}

export function validState(pending: PendingLogin | undefined, received: unknown): boolean {
  if (!pending || typeof received !== 'string' || !received || received.length > 128) return false
  const age = Date.now() - pending.createdAt
  if (age < 0 || age > 10 * 60 * 1000) return false
  const expected = Buffer.from(pending.state)
  const actual = Buffer.from(received)
  return expected.length === actual.length && timingSafeEqual(expected, actual)
}

export function verifiedUser(profile: Record<string, unknown>): PrimeUser | null {
  if (profile.email_verified !== true || typeof profile.sub !== 'string' || !profile.sub ||
      typeof profile.email !== 'string' || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(profile.email)) return null
  return {
    id: profile.sub.slice(0, 255),
    email: profile.email.slice(0, 254),
    name: typeof profile.name === 'string' ? profile.name.slice(0, 100) : profile.email.split('@')[0],
    picture: typeof profile.picture === 'string' && profile.picture.startsWith('https://') ? profile.picture.slice(0, 1024) : '',
  }
}
