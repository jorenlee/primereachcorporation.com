import { defineEventHandler, getRequestURL, sendRedirect, setHeader } from 'h3'
import { authenticatedUser } from '../utils/primeAuth.ts'

export default defineEventHandler(async (event) => {
  if (!/^\/d(?:\/|$)/.test(getRequestURL(event).pathname)) return
  setHeader(event, 'Cache-Control', 'private, no-store')
  if (!await authenticatedUser(event)) return sendRedirect(event, '/?login=required#access', 302)
})
