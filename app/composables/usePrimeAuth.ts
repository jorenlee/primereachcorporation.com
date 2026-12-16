type PrimeUser = { id: string; name: string; email: string; picture: string }

export function usePrimeAuth() {
  const user = useState<PrimeUser | null>('prime-reach-user', () => null)
  const requestFetch = useRequestFetch()
  const refresh = async () => {
    const result = await requestFetch<{ user: PrimeUser | null }>('/api/auth/session')
    user.value = result.user
    return user.value
  }
  const logout = async () => {
    await $fetch('/api/auth/logout', { method: 'POST' })
    user.value = null
    await navigateTo('/', { external: true })
  }
  return { user, refresh, logout }
}
