<script setup>
definePageMeta({ middleware: 'auth' })
useHead({ title: 'Your workspace — PrimeReach Corporation', meta: [{ name: 'robots', content: 'noindex, nofollow' }] })
</script>

<template>
  <Dashboard />
</template>
