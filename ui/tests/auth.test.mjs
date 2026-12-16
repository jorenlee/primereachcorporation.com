import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { createServer } from 'node:http'
import { after, before, test } from 'node:test'
import { createApp, defineEventHandler, toNodeListener } from 'h3'
import { newLogin, validState, verifiedUser } from '../server/utils/primeAuth.ts'

const config = { googleClientId: 'test-client', googleClientSecret: 'test-client-secret',
  authSecret: 'prime-reach-test-secret-at-least-thirty-two-characters', authOrigin: '' }
globalThis.useRuntimeConfig = () => config
const { default: start } = await import('../server/api/auth/google.get.ts')
const { default: callback } = await import('../server/api/auth/callback.get.ts')
const { default: session } = await import('../server/api/auth/session.get.ts')
const { default: logout } = await import('../server/api/auth/logout.post.ts')
const { default: protect } = await import('../server/middleware/dashboard-auth.ts')
let server, origin
before(async () => {
  const app = createApp()
  app.use(protect)
  app.use('/api/auth/google', start)
  app.use('/api/auth/callback', callback)
  app.use('/api/auth/session', session)
  app.use('/api/auth/logout', defineEventHandler(event => {
    if (event.method !== 'POST') { event.node.res.statusCode = 405; return 'Method not allowed' }
    return logout(event)
  }))
  app.use('/d', defineEventHandler(() => 'Private workspace'))
  server = createServer(toNodeListener(app))
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
  origin = `http://127.0.0.1:${server.address().port}`
})
after(async () => {
  await new Promise(resolve => server.close(resolve))
  delete globalThis.useRuntimeConfig
  delete globalThis.$fetch
})
const cookie = (response, name) => response.headers.getSetCookie().find(value => value.startsWith(`${name}=`))?.split(';')[0]
async function begin() {
  const response = await fetch(`${origin}/api/auth/google?return_to=https://evil.example`, { redirect: 'manual' })
  assert.equal(response.status, 302)
  return { response, google: new URL(response.headers.get('location')), loginCookie: cookie(response, 'prime_reach_login') }
}
async function finish(login, options = {}) {
  const query = new URLSearchParams({ state: login.google.searchParams.get('state'), code: 'test-code', ...options })
  return fetch(`${origin}/api/auth/callback?${query}`, { redirect: 'manual', headers: { Cookie: login.loginCookie } })
}
function provider(emailVerified = true) {
  const calls = []
  globalThis.$fetch = async (url, options) => {
    calls.push({ url, options })
    if (url === 'https://oauth2.googleapis.com/token') return { access_token: 'provider-token' }
    assert.equal(url, 'https://openidconnect.googleapis.com/v1/userinfo')
    assert.equal(options.headers.Authorization, 'Bearer provider-token')
    return { sub: 'google-person', name: 'Alex Cruz', email: 'alex@example.com', email_verified: emailVerified }
  }
  return calls
}

test('visitors cannot access the dashboard or fabricate a session', async () => {
  for (const headers of [{}, { Cookie: 'prime_reach_session=fake' }, { 'x-prime_reach_session-session': 'fake' }]) {
    const response = await fetch(`${origin}/d`, { redirect: 'manual', headers })
    assert.equal(response.status, 302)
    assert.equal(response.headers.get('location'), '/?login=required#access')
  }
  const response = await fetch(`${origin}/api/auth/session`)
  assert.deepEqual(await response.json(), { user: null })
  assert.match(response.headers.get('cache-control'), /no-store/)
})

test('Google authorization uses random state, PKCE, minimal scopes and an encrypted cookie', async () => {
  const first = await begin(), second = await begin()
  assert.equal(first.google.origin, 'https://accounts.google.com')
  assert.equal(first.google.searchParams.get('redirect_uri'), `${origin}/api/auth/callback`)
  assert.equal(first.google.searchParams.get('scope'), 'openid email profile')
  assert.equal(first.google.searchParams.get('code_challenge_method'), 'S256')
  assert.notEqual(first.google.searchParams.get('state'), second.google.searchParams.get('state'))
  assert.match(first.response.headers.get('set-cookie'), /HttpOnly/i)
  assert.match(first.response.headers.get('set-cookie'), /SameSite=Lax/i)
  assert.ok(!first.loginCookie.includes('verifier'))
  assert.ok(!first.google.search.includes('test-client-secret'))
})

test('successful Google sign-in grants the dashboard without putting tokens in URLs', async () => {
  const calls = provider()
  const login = await begin()
  const completed = await finish(login)
  assert.equal(completed.headers.get('location'), '/d')
  assert.equal(calls.length, 2)
  const body = new URLSearchParams(calls[0].options.body)
  assert.equal(body.get('redirect_uri'), `${origin}/api/auth/callback`)
  assert.equal(body.get('client_secret'), config.googleClientSecret)
  assert.equal(createHash('sha256').update(body.get('code_verifier')).digest('base64url'), login.google.searchParams.get('code_challenge'))
  const sessionCookie = cookie(completed, 'prime_reach_session')
  assert.ok(sessionCookie)
  assert.ok(!sessionCookie.includes('alex@example.com'))
  const headers = { Cookie: sessionCookie }
  const dashboard = await fetch(`${origin}/d`, { redirect: 'manual', headers })
  assert.equal(dashboard.status, 200)
  assert.equal(await dashboard.text(), 'Private workspace')
  const account = await fetch(`${origin}/api/auth/session`, { headers })
  assert.equal((await account.json()).user.email, 'alex@example.com')
  const repeat = await fetch(`${origin}/api/auth/google`, { redirect: 'manual', headers })
  assert.equal(repeat.headers.get('location'), '/d')
  const signedOut = await fetch(`${origin}/api/auth/logout`, { method: 'POST', headers: { ...headers, Origin: origin } })
  assert.equal(signedOut.status, 200)
  assert.equal(cookie(signedOut, 'prime_reach_session'), 'prime_reach_session=')
})

test('missing state, mismatched state and another browser cannot complete sign-in', async () => {
  const calls = provider()
  const login = await begin()
  for (const state of ['', 'wrong-state']) {
    const response = await finish(login, { state })
    assert.equal(response.headers.get('location'), '/?auth_error=invalid_state#access')
  }
  const query = new URLSearchParams({ code: 'test-code', state: login.google.searchParams.get('state') })
  const otherBrowser = await fetch(`${origin}/api/auth/callback?${query}`, { redirect: 'manual' })
  assert.equal(otherBrowser.headers.get('location'), '/?auth_error=invalid_state#access')
  assert.equal(calls.length, 0)
})

test('expired sign-in state and unverified Google accounts are rejected', async () => {
  const pending = newLogin(`${origin}/api/auth/callback`)
  assert.ok(validState(pending, pending.state))
  assert.equal(validState({ ...pending, createdAt: Date.now() - 601000 }, pending.state), false)
  assert.equal(validState({ ...pending, createdAt: Date.now() + 1000 }, pending.state), false)
  assert.equal(verifiedUser({ sub: 'id', email: 'person@example.com', email_verified: false }), null)
  provider(false)
  const completed = await finish(await begin())
  assert.equal(completed.headers.get('location'), '/?auth_error=unverified_email#access')
  assert.equal(cookie(completed, 'prime_reach_session'), undefined)
})

test('Google cancellation and provider failure return actionable errors', async () => {
  const calls = provider()
  const cancelled = await finish(await begin(), { error: 'access_denied' })
  assert.equal(cancelled.headers.get('location'), '/?auth_error=access_denied#access')
  assert.equal(calls.length, 0)
  globalThis.$fetch = async () => { throw new Error('Provider unavailable') }
  const failed = await finish(await begin())
  assert.equal(failed.headers.get('location'), '/?auth_error=oauth_failed#access')
  assert.equal(cookie(failed, 'prime_reach_session'), undefined)
})

test('logout rejects cross-origin requests and GET requests', async () => {
  const response = await fetch(`${origin}/api/auth/logout`, { method: 'POST', headers: { Origin: 'https://evil.example' } })
  assert.equal(response.status, 403)
  assert.equal((await fetch(`${origin}/api/auth/logout`)).status, 405)
})

test('production uses the configured HTTPS origin and secure cookies', async () => {
  config.authOrigin = 'https://primereach.example/api/auth'
  try {
    const login = await begin()
    assert.equal(login.google.searchParams.get('redirect_uri'), 'https://primereach.example/api/auth/callback')
    assert.match(login.response.headers.get('set-cookie'), /; Secure/i)
  } finally { config.authOrigin = '' }
})

test('missing server credentials do not start a broken OAuth redirect', async () => {
  const original = config.authSecret
  config.authSecret = ''
  try {
    const response = await fetch(`${origin}/api/auth/google`, { redirect: 'manual' })
    assert.equal(response.headers.get('location'), '/?auth_error=auth_not_configured#access')
  } finally { config.authSecret = original }
})
