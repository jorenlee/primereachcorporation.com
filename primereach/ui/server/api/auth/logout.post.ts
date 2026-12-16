import { createError, defineEventHandler, getHeader } from 'h3'
import { appSession, authOrigin } from '../../utils/primeAuth.ts'

export default defineEventHandler(async (event) => {
  if (getHeader(event, 'origin') !== authOrigin(event)) {
    throw createError({ statusCode: 403, statusMessage: 'Invalid request origin' })
  }
  const session = await appSession(event)
  await session.clear()
  return { ok: true }
})
