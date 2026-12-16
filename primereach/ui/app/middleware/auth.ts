export default defineNuxtRouteMiddleware(async () => {
  const { refresh } = usePrimeAuth()
  try {
    if (await refresh()) return
  } catch {
    return navigateTo('/?auth_error=oauth_failed#access')
  }
  return navigateTo('/?login=required#access')
})
