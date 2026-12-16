<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    name?: string
    picture?: string
    size?: number
  }>(),
  {
    name: '',
    picture: '',
    size: 40,
  },
)

const imageFailed = ref(false)
watch(
  () => props.picture,
  () => {
    imageFailed.value = false
  },
)

const initials = computed(() => {
  const parts = (props.name || 'PR').trim().split(/\s+/).filter(Boolean)
  return parts.slice(0, 2).map((part) => part[0]?.toUpperCase() || '').join('') || 'PR'
})
</script>

<template>
  <span
    class="inline-grid place-items-center shrink-0 overflow-hidden rounded-full bg-[#f4dede] text-[#b51f24] text-[0.86rem] font-bold align-middle"
    :style="{ width: `${size}px`, height: `${size}px` }"
    aria-hidden="true"
  >
    <img
      v-if="picture && !imageFailed"
      :src="picture"
      alt=""
      :width="size"
      :height="size"
      class="block w-full h-full object-cover"
      referrerpolicy="no-referrer"
      @error="imageFailed = true"
    />
    <span v-else>{{ initials }}</span>
  </span>
</template>
