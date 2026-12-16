<script setup>
const { user } = usePrimeAuth()

defineProps({
  light: {
    type: Boolean,
    default: false,
  },
})
</script>

<template>
  <NuxtLink
    v-if="user"
    to="/d"
    :class="[
      'inline-flex max-w-full items-center justify-center gap-2.5 min-h-[44px] px-4 rounded-lg text-[0.92rem] font-semibold tracking-[-0.01em] border transition-[background-color,border-color,color,transform] duration-150 hover:-translate-y-px [&_svg]:shrink-0',
      light
        ? 'bg-white text-[#1d1918] border-[#dededc] hover:bg-[#f6f6f4] hover:border-[#b51f24]'
        : 'bg-[#1d1918] text-white border-[#1d1918] hover:bg-[#332d2b] hover:border-[#332d2b]',
    ]"
  >
    <GoogleIcon /> Continue with Google
  </NuxtLink>
  <a
    v-else
    href="/api/auth/google"
    :class="[
      'inline-flex max-w-full items-center justify-center gap-2.5 min-h-[44px] px-4 rounded-lg text-[0.92rem] font-semibold tracking-[-0.01em] border transition-[background-color,border-color,color,transform] duration-150 hover:-translate-y-px [&_svg]:shrink-0',
      light
        ? 'bg-white text-[#1d1918] border-[#dededc] hover:bg-[#f6f6f4] hover:border-[#b51f24]'
        : 'bg-[#1d1918] text-white border-[#1d1918] hover:bg-[#332d2b] hover:border-[#332d2b]',
    ]"
  >
    <GoogleIcon />
    Login
  </a>
</template>
