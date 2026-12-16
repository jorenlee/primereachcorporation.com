import { defineEventHandler, setHeader } from 'h3'
import { authenticatedUser } from '../../utils/primeAuth.ts'

export default defineEventHandler(async (event) => {
  setHeader(event, 'Cache-Control', 'private, no-store')
  return { user: await authenticatedUser(event) }
})
