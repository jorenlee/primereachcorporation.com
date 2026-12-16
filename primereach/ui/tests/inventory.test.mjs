import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { after, before, test } from 'node:test'
import { createApp, createRouter, defineEventHandler, toNodeListener } from 'h3'
import { appSession } from '../server/utils/primeAuth.ts'

const config = {
  googleClientId: 'test', googleClientSecret: 'test', authSecret: 'inventory-test-secret-at-least-thirty-two-characters',
  authOrigin: '', inventoryApiBase: 'http://127.0.0.1:8000', inventoryApiToken: 'private-read-only-token',
}
globalThis.useRuntimeConfig = () => config
const { default: inventory } = await import('../server/api/inventory/[resource].get.ts')
let server, origin, sessionCookie
before(async () => {
  const app = createApp()
  app.use('/test-session', defineEventHandler(async event => {
    const session = await appSession(event)
    await session.update({ user: { id: 'google-test', name: 'Test User', email: 'test@example.com', picture: '' } })
    return { ok: true }
  }))
  const router = createRouter()
  router.get('/api/inventory/:resource', inventory)
  app.use(router.handler)
  server = createServer(toNodeListener(app))
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
  origin = `http://127.0.0.1:${server.address().port}`
  const response = await fetch(`${origin}/test-session`)
  sessionCookie = response.headers.getSetCookie().find(value => value.startsWith('prime_reach_session='))?.split(';')[0]
  assert.ok(sessionCookie)
})
after(async () => {
  await new Promise(resolve => server.close(resolve))
  delete globalThis.useRuntimeConfig
  delete globalThis.$fetch
})
const headers = () => ({ Cookie: sessionCookie })

test('inventory requires a genuine signed-in session', async () => {
  for (const requestHeaders of [{}, { Cookie: 'prime_reach_session=fake' }]) {
    const response = await fetch(`${origin}/api/inventory/products`, { headers: requestHeaders })
    assert.equal(response.status, 401)
    assert.match(response.headers.get('cache-control'), /no-store/)
  }
})
test('signed-in catalog reads forward only approved filters and keep the token private', async () => {
  globalThis.$fetch = async (url, options) => {
    assert.equal(url, '/api/products/')
    assert.equal(options.baseURL, 'http://127.0.0.1:8000')
    assert.equal(options.headers.Authorization, 'Token private-read-only-token')
    assert.deepEqual(options.query, { search: 'BJFUN', is_new: 'true' })
    return { count: 1, results: [{ sku: 'BJFUN' }] }
  }
  const response = await fetch(`${origin}/api/inventory/products?search=BJFUN&is_new=true&url=https://evil.example`, { headers: headers() })
  assert.equal(response.status, 200)
  const body = await response.text()
  assert.equal(JSON.parse(body).count, 1)
  assert.ok(!body.includes(config.inventoryApiToken))
})
test('unknown resources and write requests cannot reach Django', async () => {
  globalThis.$fetch = () => assert.fail('Django must not be called')
  assert.equal((await fetch(`${origin}/api/inventory/stock-movements`, { headers: headers() })).status, 404)
  assert.ok([404, 405].includes((await fetch(`${origin}/api/inventory/products`, { method: 'POST', headers: headers() })).status))
})
test('missing configuration and backend failures produce safe errors', async () => {
  config.inventoryApiToken = ''
  assert.equal((await fetch(`${origin}/api/inventory/products`, { headers: headers() })).status, 503)
  config.inventoryApiToken = 'private-read-only-token'
  globalThis.$fetch = () => { throw new Error('internal backend details') }
  const response = await fetch(`${origin}/api/inventory/products`, { headers: headers() })
  assert.equal(response.status, 502)
  assert.ok(!(await response.text()).includes('internal backend details'))
  globalThis.$fetch = () => { throw { response: { status: 400 } } }
  assert.equal((await fetch(`${origin}/api/inventory/products`, { headers: headers() })).status, 400)
})

test('live Django catalog reaches a signed-in frontend session', { skip: process.env.TEST_INVENTORY_LIVE !== '1' }, async () => {
  const { readFile } = await import('node:fs/promises')
  const { parseEnv } = await import('node:util')
  const env = parseEnv(await readFile(new URL('../.env', import.meta.url), 'utf8'))
  config.inventoryApiBase = env.NUXT_INVENTORY_API_BASE
  config.inventoryApiToken = env.NUXT_INVENTORY_API_TOKEN
  globalThis.$fetch = async (path, options) => {
    const url = new URL(path, options.baseURL)
    for (const [key, value] of Object.entries(options.query)) url.searchParams.set(key, value)
    const response = await fetch(url, { headers: options.headers })
    if (!response.ok) throw { response: { status: response.status } }
    return response.json()
  }
  const response = await fetch(`${origin}/api/inventory/products?is_active=true`, { headers: headers() })
  assert.equal(response.status, 200)
  const data = await response.json()
  assert.equal(data.count, 20)
  assert.ok(data.results.every(product => product.units.length && product.image_url.endsWith('/static/inventory/no-image.svg')))
  assert.equal((await fetch(data.results[0].image_url)).status, 200)
  for (const resource of ['principals', 'categories', 'brands']) {
    const result = await fetch(`${origin}/api/inventory/${resource}`, { headers: headers() })
    assert.equal(result.status, 200)
    assert.ok((await result.json()).count > 0)
  }
})
