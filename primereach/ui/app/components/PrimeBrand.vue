<script setup lang="ts">
const LOGO_URL =
  'https://fpstorage.sgp1.cdn.digitaloceanspaces.com/www.primereachcorporation.com/PrimeReachV2.png'

type BrandVariant = 'header' | 'hero' | 'footer' | 'sidebar'

const props = withDefaults(
  defineProps<{
    variant?: BrandVariant
  }>(),
  {
    variant: 'header',
  },
)

const sizeClasses: Record<BrandVariant, string> = {
  header: 'h-[48px] sm:h-[60px]',
  hero: 'h-[96px] sm:h-[120px] lg:h-[144px] xl:h-[160px]',
  footer: 'h-[48px]',
  sidebar: 'h-[36px] sm:h-[42px] lg:h-[52px]',
}
</script>

<template>
  <NuxtLink
    to="/"
    class="inline-flex max-w-full items-center shrink-0 focus-visible:rounded-md"
    aria-label="PrimeReach Corporation home"
  >
    <span class="inline-flex max-w-full items-center bg-transparent p-0 border-0 rounded-none shadow-none">
      <img
        :src="LOGO_URL"
        alt="PrimeReach Corporation"
        :class="['block w-auto max-w-full object-contain', sizeClasses[props.variant]]"
      />
    </span>
  </NuxtLink>
</template>
