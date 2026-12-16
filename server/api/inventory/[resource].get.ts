import { createError, defineEventHandler, getQuery, getRouterParam, setHeader } from 'h3'
import { authenticatedUser } from '../../utils/primeAuth.ts'

const resources = new Set(['products', 'principals', 'categories', 'brands'])
const queryFields = new Set(['search', 'principal', 'category', 'brand', 'is_new', 'is_promo', 'is_active', 'low_stock', 'ordering', 'page'])

export default defineEventHandler(async (event) => {
  setHeader(event, 'Cache-Control', 'private, no-store')
  const user = await authenticatedUser(event)
  if (!user) throw createError({ statusCode: 401, statusMessage: 'Sign in to view inventory' })
  const resource = getRouterParam(event, 'resource') || ''
  if (!resources.has(resource)) throw createError({ statusCode: 404, statusMessage: 'Inventory resource not found' })
  const config = useRuntimeConfig(event)
  if (!config.inventoryApiToken) throw createError({ statusCode: 503, statusMessage: 'Inventory connection is not configured' })
  const query: Record<string, string> = {}
  for (const [key, value] of Object.entries(getQuery(event))) {
    if (queryFields.has(key) && typeof value === 'string') query[key] = value
  }
  try {
    return await $fetch(`/api/${resource}/`, {
      baseURL: String(config.inventoryApiBase),
      headers: { Authorization: `Token ${config.inventoryApiToken}`, 'X-Prime-User-Email': user.email },
      query, timeout: 5000, retry: 0,
    })
  } catch (error: any) {
    if (error?.response?.status === 400) throw createError({ statusCode: 400, statusMessage: 'Invalid inventory filters' })
    throw createError({ statusCode: 502, statusMessage: 'Inventory service is unavailable. Please try again.' })
  }
})
