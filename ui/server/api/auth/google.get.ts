import { defineEventHandler, sendRedirect } from 'h3'
import { authenticatedUser, authConfig, authOrigin, codeChallenge, configured, loginSession, newLogin } from '../../utils/primeAuth.ts'

export default defineEventHandler(async (event) => {
  const config = authConfig(event)
  if (!configured(config)) return sendRedirect(event, '/?auth_error=auth_not_configured#access', 302)
  if (await authenticatedUser(event)) return sendRedirect(event, '/d', 302)
  const session = await loginSession(event)
  const pending = newLogin(`${authOrigin(event)}/api/auth/callback`)
  await session.update({ pending })
  const params = new URLSearchParams({
    client_id: config.clientId,
    redirect_uri: pending.redirectUri,
    response_type: 'code',
    scope: 'openid email profile',
    prompt: 'select_account',
    state: pending.state,
    code_challenge: codeChallenge(pending.verifier),
    code_challenge_method: 'S256',
  })
  return sendRedirect(event, `https://accounts.google.com/o/oauth2/v2/auth?${params}`, 302)
})
