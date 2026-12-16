import { defineEventHandler, getQuery, sendRedirect } from 'h3'
import { appSession, authConfig, authOrigin, configured, loginSession, validState, verifiedUser } from '../../utils/primeAuth.ts'

export default defineEventHandler(async (event) => {
  const config = authConfig(event)
  const fail = (error: string) => sendRedirect(event, `/?auth_error=${error}#access`, 302)
  if (!configured(config)) return fail('auth_not_configured')
  const query = getQuery(event)
  const session = await loginSession(event)
  const pending = session.data.pending
  if (!validState(pending, query.state)) return fail('invalid_state')
  // Consume state before token exchange, including cancellation and failure paths.
  await session.clear()
  if (query.error) return fail(query.error === 'access_denied' ? 'access_denied' : 'oauth_failed')
  if (typeof query.code !== 'string' || !query.code || !pending ||
      pending.redirectUri !== `${authOrigin(event)}/api/auth/callback`) return fail('invalid_state')
  try {
    const token = await $fetch<{ access_token?: string }>('https://oauth2.googleapis.com/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ code: query.code, client_id: config.clientId,
        client_secret: config.clientSecret, redirect_uri: pending.redirectUri,
        grant_type: 'authorization_code', code_verifier: pending.verifier }).toString(),
      timeout: 15000, retry: 0,
    })
    if (!token.access_token) return fail('oauth_failed')
    const profile = await $fetch<Record<string, unknown>>('https://openidconnect.googleapis.com/v1/userinfo', {
      headers: { Authorization: `Bearer ${token.access_token}` }, timeout: 10000, retry: 0,
    })
    const user = verifiedUser(profile)
    if (!user) return fail('unverified_email')
    const signedIn = await appSession(event)
    await signedIn.update({ user })
    return sendRedirect(event, '/d', 302)
  } catch {
    // Do not log authorization codes, tokens, provider payloads, or credentials.
    return fail('oauth_failed')
  }
})
