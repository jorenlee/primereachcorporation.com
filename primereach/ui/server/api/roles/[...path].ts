import { createError, defineEventHandler, getHeader, getQuery, getRequestURL, getRouterParam, readBody, sendNoContent, setHeader, setResponseStatus } from 'h3'
import { authenticatedUser } from '../../utils/primeAuth.ts'

export default defineEventHandler(async event => {
  setHeader(event, 'Cache-Control', 'private, no-store')
  const user = await authenticatedUser(event)
  if (!user) throw createError({ statusCode: 401, statusMessage: 'Sign in to view roles' })
  const path = getRouterParam(event, 'path') || ''
  if (!/^(?:me|[1-9]\d*)?$/.test(path)) throw createError({ statusCode: 404, statusMessage: 'Role not found' })
  const method = event.method
  if (!['GET', 'POST', 'PATCH', 'PUT', 'DELETE'].includes(method) ||
    (path === 'me' && method !== 'GET') || (!path && !['GET', 'POST'].includes(method)) || (path && method === 'POST')) {
    throw createError({ statusCode: 405, statusMessage: 'Method not allowed' })
  }
  if (method !== 'GET' && getHeader(event, 'origin') !== getRequestURL(event).origin) {
    throw createError({ statusCode: 403, statusMessage: 'Invalid request origin' })
  }
  const config = useRuntimeConfig(event)
  if (!config.inventoryApiToken) throw createError({ statusCode: 503, statusMessage: 'Workspace connection is not configured' })
  let body
  if (['POST', 'PUT', 'PATCH'].includes(method)) {
    const input = await readBody(event)
    if (!input || typeof input !== 'object' || Array.isArray(input)) throw createError({ statusCode: 400, statusMessage: 'Invalid role details' })
    body = Object.fromEntries(['name', 'email', 'role'].filter(key => key in input).map(key => [key, input[key]]))
  }
  const query: Record<string, string> = {}
  for (const [key, value] of Object.entries(getQuery(event))) {
    if (['page', 'search', 'ordering'].includes(key) && typeof value === 'string') query[key] = value
  }
  try {
    const result = await $fetch(`/api/roles/${path ? `${path}/` : ''}`, {
      baseURL: String(config.inventoryApiBase), method: method as 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE',
      headers: { Authorization: `Token ${config.inventoryApiToken}`, 'X-Prime-User-Email': user.email },
      query, body, timeout: 5000, retry: 0,
    })
    if (method === 'DELETE') return sendNoContent(event)
    setResponseStatus(event, method === 'POST' ? 201 : 200)
    return result
  } catch (error: any) {
    const status = error?.response?.status
    if ([400, 403, 404].includes(status)) {
      throw createError({ statusCode: status, statusMessage: status === 403 ? 'You do not have permission for this action' : 'Unable to save role', data: error.data })
    }
    throw createError({ statusCode: 502, statusMessage: 'Roles are unavailable. Please try again.' })
  }
})
