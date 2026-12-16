<script setup>
import { computed, ref } from 'vue'

const menuOpen = ref(false)
const { refresh } = usePrimeAuth()
await refresh()

const route = useRoute()
const authError = computed(
  () =>
    ({
      access_denied: 'Sign-in was cancelled. You can try again whenever you are ready.',
      invalid_state: 'Your sign-in request expired. Please start again.',
      auth_not_configured: 'Google sign-in needs to be configured by your administrator.',
      oauth_failed: 'We could not complete Google sign-in. Please try again.',
      unverified_email: 'Please use a Google account with a verified email address.',
    })[String(route.query.auth_error)] || '',
)

const questions = [
  {
    title: 'What is PrimeReach Corporation?',
    answer:
      'PrimeReach Corporation gives you a focused inventory and sales workspace. Get a clear introduction to stock visibility, sales activity, and the daily movement of your business.',
  },
  {
    title: 'How do I access the dashboard?',
    answer:
      'Select Login and choose your Google account. Once sign-in is complete, you will be taken directly to your dashboard.',
  },
  {
    title: 'Are the numbers in the preview real?',
    answer:
      'The preview uses illustrative data so you can explore the interface. Your signed-in dashboard is separate and does not include these sample figures.',
  },
]

useHead({ title: 'PrimeReach Corporation — A clearer view of your business' })
</script>

<template>
  <div class="min-h-dvh min-w-0 w-full flex flex-col justify-between bg-[#f6f6f4] text-[#1d1918]">
    <nav
      v-if="menuOpen"
      id="mobile-nav"
      class="md:hidden border-b border-[#dededc] bg-[#f6f6f4] px-5 py-4 flex flex-col gap-3 text-[0.95rem] font-semibold text-[#1d1918]"
      aria-label="Mobile navigation"
    >
      <a class="py-1.5 hover:text-[#b51f24]" href="#platform" @click="menuOpen = false">The platform</a>
      <a class="py-1.5 hover:text-[#b51f24]" href="#workflow" @click="menuOpen = false">How it works</a>
      <a class="py-1.5 hover:text-[#b51f24]" href="#questions" @click="menuOpen = false">FAQs</a>
      <a class="py-1.5 text-[#b51f24]" href="/d">Open workspace</a>
    </nav>

    <main id="main" class="flex-1 w-full flex items-center">
      <section class="w-full max-w-[1760px] mx-auto px-4 sm:px-8 md:px-10 lg:px-14 xl:px-20 py-6 md:py-8 grid grid-cols-[minmax(0,1fr)] lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)] gap-8 lg:gap-12 xl:gap-16 items-center">
        <div class="min-w-0">
          <div class="w-full flex justify-center md:max-w-[28rem] mb-6">
            <PrimeBrand variant="hero" />
          </div>

          <h1 class="text-[clamp(2.1rem,5.4vw,4.35rem)] font-extrabold leading-[1.03] tracking-[-0.04em] text-[#1d1918] [overflow-wrap:anywhere]">
            PrimeReach
            <span class="text-[#b51f24]">Corporation<span class="text-[#1d1918]">.</span></span>
          </h1>

          <p class="mt-5 text-[0.94rem] sm:text-[1.15rem] leading-[1.6] text-[#707074] max-w-[34rem] [overflow-wrap:anywhere]">
            www.primereachcorporation.com
          </p>

          <div class="mt-7 flex flex-wrap items-center gap-4">
            <Login />

            <a
              class="min-h-11 inline-flex items-center gap-2 px-1 py-2 text-[0.94rem] font-semibold text-[#1d1918] hover:text-[#b51f24] transition-colors [&_svg]:w-[16px] [&_svg]:h-[16px]"
              href="#platform"
            >
              Take a closer look
              <PrimeIcon name="plus" />
            </a>
          </div>

          <div class="mt-5 inline-flex items-start sm:items-center gap-2 text-[0.86rem] font-medium text-[#707074] [&_svg]:w-[16px] [&_svg]:h-[16px] [&_svg]:shrink-0 [&_svg]:text-[#b51f24]">
            <PrimeIcon name="shield" />
            <span>Your Google account. Your business workspace.</span>
          </div>

          <div
            v-if="authError"
            class="mt-4 max-w-[34rem] px-4 py-3 rounded-[10px] border border-[#f2c6c6] bg-[#fdf2f2] text-[#94171b] text-[0.88rem] font-medium"
            role="alert"
          >
            {{ authError }}
          </div>
          <div
            v-else-if="route.query.login === 'required'"
            class="mt-4 max-w-[34rem] px-4 py-3 rounded-[10px] border border-[#f2c6c6] bg-[#fdf2f2] text-[#94171b] text-[0.88rem] font-medium"
            role="status"
          >
            Sign in with Google to open your dashboard.
          </div>

        </div>

        <div id="platform" class="min-w-0 w-full max-w-[44rem] mx-auto lg:max-w-none">
          <div class="flex flex-wrap items-center justify-between gap-2 text-[0.6rem] sm:text-[0.68rem] font-bold tracking-[0.1em] sm:tracking-[0.14em] text-[#707074] uppercase mb-3 px-1">
            <span>A CLEARER PERSPECTIVE</span>
            <span class="text-[#b51f24]">PRC / WORKSPACE</span>
          </div>

          <WorkspacePreview />

          <div class="mt-3.5 flex items-center gap-3 text-[0.82rem] font-medium text-[#707074] px-1">
            <span class="w-6 h-0.5 bg-[#b51f24] shrink-0" />
            <span>Centralize Management System</span>
          </div>
        </div>
      </section>

     
    </main>

    <footer class="w-full max-w-[1760px] mx-auto px-4 sm:px-8 md:px-10 lg:px-14 xl:px-20 py-4 md:py-5 border-t border-[#dededc] flex flex-col sm:flex-row sm:flex-wrap items-center justify-between gap-3 sm:gap-4 text-center sm:text-left text-[0.8rem] sm:text-[0.86rem] text-[#707074]">
      <PrimeBrand variant="footer" />
      <p>Powered By JL.MJP.RD</p>
      <span>© {{ new Date().getFullYear() }} PrimeReach Corporation</span>
    </footer>
  </div>
</template>
