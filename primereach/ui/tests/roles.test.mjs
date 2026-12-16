import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { after, before, test } from 'node:test'
import { createApp, createRouter, defineEventHandler, toNodeListener } from 'h3'
import { appSession } from '../server/utils/primeAuth.ts'

const config = {
  googleClientId: 'test', googleClientSecret: 'test', authSecret: 'roles-test-secret-at-least-thirty-two-characters',
  authOrigin: '', inventoryApiBase: 'http://127.0.0.1:8000', inventoryApiToken: 'private-service-token',
}
globalThis.useRuntimeConfig = () => config
const { default: roles } = await import('../server/api/roles/[...path].ts')
let server, origin, sessionCookie
before(async () => {
  const app = createApp()
  app.use('/test-session', defineEventHandler(async event => {
    const session = await appSession(event)
    await session.update({ user: { id: 'google-test', name: 'Jo Renlee S. Luna', email: 'jorenlee.luna@lsu.edu.ph', picture: '' } })
    return { ok: true }
  }))
  const router = createRouter()
  router.use('/api/roles/', roles)
  router.use('/api/roles/:path', roles)
  app.use(router.handler)
  server = createServer(toNodeListener(app))
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
  origin = `http://127.0.0.1:${server.address().port}`
  const response = await fetch(`${origin}/test-session`)
  sessionCookie = response.headers.getSetCookie().find(value => value.startsWith('prime_reach_session='))?.split(';')[0]
})
after(async () => {
  await new Promise(resolve => server.close(resolve))
  delete globalThis.useRuntimeConfig
  delete globalThis.$fetch
})
const headers = () => ({ Cookie: sessionCookie, Origin: origin, 'Content-Type': 'application/json' })

test('roles require a signed-in session and never trust browser identity headers', async () => {
  globalThis.$fetch = () => assert.fail('Unauthenticated requests must not reach Django')
  assert.equal((await fetch(`${origin}/api/roles/`, { headers: { 'X-Prime-User-Email': 'jorenlee.luna@lsu.edu.ph' } })).status, 401)
  globalThis.$fetch = async (path, options) => {
    assert.equal(path, '/api/roles/me/')
    assert.equal(options.headers['X-Prime-User-Email'], 'jorenlee.luna@lsu.edu.ph')
    assert.equal(options.headers.Authorization, 'Token private-service-token')
    return { role: 'Super Admin' }
  }
  const response = await fetch(`${origin}/api/roles/me`, { headers: { ...headers(), 'X-Prime-User-Email': 'attacker@example.com' } })
  assert.equal(response.status, 200)
  assert.match(response.headers.get('cache-control'), /no-store/)
  assert.equal((await response.json()).role, 'Super Admin')
})
test('role writes require same-origin requests and forward only role fields', async () => {
  globalThis.$fetch = () => assert.fail('Cross-origin write must not reach Django')
  assert.equal((await fetch(`${origin}/api/roles/`, { method: 'POST', headers: { ...headers(), Origin: 'https://evil.example' }, body: '{}' })).status, 403)
  globalThis.$fetch = async (path, options) => {
    assert.equal(path, '/api/roles/')
    assert.equal(options.method, 'POST')
    assert.deepEqual(options.body, { name: 'Example', email: 'example@example.com', role: 'Staff' })
    return { id: 2, ...options.body }
  }
  const response = await fetch(`${origin}/api/roles/`, { method: 'POST', headers: headers(), body: JSON.stringify({ name: 'Example', email: 'example@example.com', role: 'Staff', is_superuser: true }) })
  assert.equal(response.status, 201)
})
test('backend denials and validation errors are preserved', async () => {
  for (const status of [400, 403, 404]) {
    globalThis.$fetch = () => { throw { response: { status }, data: { detail: 'Denied by role policy' } } }
    const response = await fetch(`${origin}/api/roles/2`, { method: 'DELETE', headers: headers() })
    assert.equal(response.status, status)
    assert.equal((await response.json()).data.detail, 'Denied by role policy')
  }
  globalThis.$fetch = async () => undefined
  assert.equal((await fetch(`${origin}/api/roles/2`, { method: 'DELETE', headers: headers() })).status, 204)
})
test('invalid paths and methods cannot be proxied', async () => {
  globalThis.$fetch = () => assert.fail('Invalid route must not reach Django')
  assert.equal((await fetch(`${origin}/api/roles/users`, { headers: headers() })).status, 404)
  assert.equal((await fetch(`${origin}/api/roles/me`, { method: 'DELETE', headers: headers() })).status, 405)
})
test('live Django returns the seeded Super Admin through the session bridge', { skip: process.env.TEST_INVENTORY_LIVE !== '1' }, async () => {
  const { readFile } = await import('node:fs/promises')
  const { parseEnv } = await import('node:util')
  const env = parseEnv(await readFile(new URL('../.env', import.meta.url), 'utf8'))
  config.inventoryApiBase = env.NUXT_INVENTORY_API_BASE
  config.inventoryApiToken = env.NUXT_INVENTORY_API_TOKEN
  globalThis.$fetch = async (path, options) => {
    const url = new URL(path, options.baseURL)
    const response = await fetch(url, { headers: options.headers })
    if (!response.ok) throw { response: { status: response.status } }
    return response.json()
  }
  const me = await fetch(`${origin}/api/roles/me`, { headers: headers() })
  assert.equal(me.status, 200)
  assert.equal((await me.json()).role, 'Super Admin')
  const response = await fetch(`${origin}/api/roles/`, { headers: headers() })
  assert.equal(response.status, 200)
  assert.ok((await response.json()).results.some(member => member.email === 'jorenlee.luna@lsu.edu.ph' && member.name === 'Jo Renlee S. Luna'))
})
