<script setup>
import { computed, ref } from 'vue'

const { user, logout } = usePrimeAuth()
const activeTab = ref('Overview')
const signingOut = ref(false)
const logoutError = ref('')

const firstName = computed(() => user.value?.name?.split(' ')[0] || 'there')
const tabDescription = computed(
  () =>
    ({
      Overview: 'A clearer perspective starts here.',
      Inventory: 'A dedicated view for the products behind your business.',
      Sales: 'A dedicated view for the transactions that move your business.',
      Roles: 'Manage the people and permissions in your workspace.',
      Payroll: '',
    })[activeTab.value],
)

async function signOut() {
  if (signingOut.value) return
  signingOut.value = true
  logoutError.value = ''
  try {
    await logout()
  } catch {
    logoutError.value = 'We could not sign you out. Please try again.'
  } finally {
    signingOut.value = false
  }
}
</script>

<template>
  <div class="min-h-dvh grid grid-cols-[minmax(0,1fr)] grid-rows-[auto_minmax(0,1fr)] lg:grid-cols-[248px_minmax(0,1fr)] lg:grid-rows-1 bg-[#f6f6f4] text-[#1d1918]">
    <aside class="bg-white border-b lg:border-b-0 lg:border-r border-[#dededc] px-3 pt-3 pb-2 sm:px-6 lg:px-5 lg:py-6 grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 gap-y-2 lg:flex lg:flex-col lg:items-stretch lg:gap-5 lg:justify-between lg:sticky lg:top-0 lg:h-dvh lg:overflow-y-auto">
      <div class="contents lg:flex lg:flex-col lg:gap-6">
        <PrimeBrand variant="sidebar" class="justify-self-start lg:w-full lg:justify-center" />

        <div class="col-span-2 row-start-2 min-w-0 lg:col-auto lg:row-auto">
          <p class="hidden lg:block text-[0.68rem] font-bold tracking-[0.14em] text-[#707074] uppercase mb-2 px-2.5">
            YOUR WORKSPACE
          </p>
          <nav class="grid grid-cols-5 lg:flex lg:flex-col gap-1 lg:gap-1.5" aria-label="Dashboard sections">
            <button
              v-for="tab in ['Overview', 'Inventory', 'Sales', 'Roles', 'Payroll']"
              :key="tab"
              :class="[
                'min-w-0 min-h-14 lg:min-h-11 inline-flex flex-col lg:flex-row justify-center lg:justify-start items-center gap-1 lg:gap-2.5 px-1 lg:px-3 py-2 lg:py-2.5 rounded-[10px] text-[0.65rem] min-[360px]:text-[0.72rem] sm:text-[0.8rem] lg:text-[0.9rem] text-center lg:text-left transition-colors [&_svg]:w-[18px] [&_svg]:h-[18px] [&_svg]:shrink-0',
                activeTab === tab
                  ? 'bg-[#f4dede] text-[#b51f24] font-bold'
                  : 'text-[#707074] font-medium hover:bg-[#f6f6f4] hover:text-[#1d1918]',
              ]"
              :aria-pressed="activeTab === tab"
              @click="activeTab = tab"
            >
              <PrimeIcon
                :name="
                  tab === 'Overview'
                    ? 'grid'
                    : tab === 'Inventory'
                      ? 'box'
                      : tab === 'Roles'
                        ? 'users'
                        : tab === 'Payroll'
                          ? 'wallet'
                          : 'receipt'
                "
              />
              {{ tab }}
            </button>
          </nav>
        </div>
      </div>

      <NuxtLink
        to="/"
        class="col-start-2 row-start-1 min-h-11 inline-flex items-center gap-2 px-2 lg:px-3 py-2.5 rounded-[10px] text-[0.76rem] lg:text-[0.88rem] font-semibold text-[#707074] hover:bg-[#f6f6f4] hover:text-[#1d1918] transition-colors [&_svg]:w-[17px] [&_svg]:h-[17px] [&_svg]:shrink-0"
      >
        <PrimeIcon name="layers" />
        PrimeReach home
      </NuxtLink>
    </aside>

    <div class="min-w-0 flex flex-col">
      <header class="bg-white border-b border-[#dededc] px-4 sm:px-8 py-3 flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
        <span class="hidden sm:block text-[0.88rem] text-[#707074]">
          Workspace / <strong class="font-bold text-[#1d1918]">{{ activeTab }}</strong>
        </span>

        <div class="w-full sm:w-auto min-w-0 sm:max-w-full flex items-center gap-2 sm:gap-3">
          <ProfileAvatar :name="user?.name" :picture="user?.picture" :size="36" />
          <div class="min-w-0 flex-1 mr-1">
            <b class="block truncate text-[0.82rem] sm:text-[0.88rem] font-bold text-[#1d1918] leading-tight" :title="user?.name">{{ user?.name }}</b>
            <small class="block truncate text-[0.7rem] sm:text-[0.76rem] text-[#707074] leading-tight" :title="user?.email">{{ user?.email }}</small>
          </div>
          <button
            class="shrink-0 min-h-11 inline-flex items-center gap-1.5 px-2.5 sm:px-3.5 py-2 rounded-[9px] border border-[#dededc] bg-white text-[0.76rem] sm:text-[0.84rem] font-semibold text-[#1d1918] hover:border-[#b51f24] hover:text-[#b51f24] disabled:opacity-60 transition-colors [&_svg]:w-[16px] [&_svg]:h-[16px]"
            :disabled="signingOut"
            @click="signOut"
          >
            <PrimeIcon name="logout" />
            {{ signingOut ? 'Signing out…' : 'Sign out' }}
          </button>
        </div>
      </header>

      <main class="flex-1 min-w-0 w-full px-3 min-[360px]:px-4 sm:px-8 xl:px-10 py-5 sm:py-6 flex flex-col gap-4 sm:gap-6">
        <div class="flex flex-wrap items-start justify-between gap-3 sm:gap-4">
          <div class="min-w-0">
            <div class="inline-flex items-center gap-2 text-[0.6rem] sm:text-[0.72rem] font-bold tracking-[0.1em] sm:tracking-[0.14em] text-[#707074] uppercase mb-2">
              <span class="w-[18px] h-0.5 bg-[#b51f24] shrink-0" />
              PRIMEREACH CORPORATION WORKSPACE
            </div>
            <h1 class="text-[clamp(1.75rem,3vw,2.4rem)] font-extrabold tracking-[-0.03em] leading-tight text-[#1d1918] [overflow-wrap:anywhere]">
              {{ activeTab === 'Overview' ? `Welcome, ${firstName}.` : activeTab }}
            </h1>
            <p v-if="tabDescription" class="mt-1.5 text-[0.98rem] text-[#707074]">
              {{ tabDescription }}
            </p>
          </div>

          <span class="inline-flex items-center gap-2 px-3.5 py-2 rounded-full bg-[#fdf2f2] border border-[#f2c6c6] text-[#94171b] text-[0.82rem] font-semibold shrink-0 [&_svg]:w-[16px] [&_svg]:h-[16px]">
            <PrimeIcon name="shield" />
            Signed in with Google
          </span>
        </div>

        <p
          v-if="logoutError"
          class="px-4 py-3 rounded-[10px] border border-[#f2c6c6] bg-[#fdf2f2] text-[#94171b] text-[0.88rem] font-medium"
          role="alert"
        >
          {{ logoutError }}
        </p>

        <template v-if="activeTab === 'Overview'">
          <section class="p-4 sm:p-7 rounded-[16px] bg-white border border-[#dededc] flex flex-col sm:flex-row sm:items-center justify-between gap-5 [&_svg]:w-11 [&_svg]:h-11 [&_svg]:text-[#b51f24] [&_svg]:shrink-0">
            <div class="min-w-0">
              <h2 class="text-[1.25rem] font-extrabold tracking-[-0.02em] text-[#1d1918]">
                You’re in. Make yourself at home.
              </h2>
              <p class="mt-1.5 text-[0.94rem] leading-[1.6] text-[#707074] max-w-[42rem]">
                Your Google sign-in is complete. This is your workspace introduction. The sample figures on the landing
                page are kept separate from your account.
              </p>
            </div>
            <PrimeIcon name="box" />
          </section>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-3 sm:gap-4 [&>article]:min-w-0 [&>article]:p-4 sm:[&>article]:p-6">
            <article class="p-6 rounded-[16px] bg-white border border-[#dededc] flex flex-col gap-2.5 [&_svg]:w-6 [&_svg]:h-6 [&_svg]:text-[#b51f24]">
              <PrimeIcon name="box" />
              <h3 class="text-[1.04rem] font-bold text-[#1d1918] mt-1">Inventory</h3>
              <p class="text-[0.9rem] leading-[1.55] text-[#707074]">
                A place for your product catalog, stock levels, and stock movements.
              </p>
            </article>

            <article class="p-6 rounded-[16px] bg-white border border-[#dededc] flex flex-col gap-2.5 [&_svg]:w-6 [&_svg]:h-6 [&_svg]:text-[#b51f24]">
              <PrimeIcon name="receipt" />
              <h3 class="text-[1.04rem] font-bold text-[#1d1918] mt-1">Sales</h3>
              <p class="text-[0.9rem] leading-[1.55] text-[#707074]">
                A place for your transactions, sales activity, and day-to-day performance.
              </p>
            </article>

            <article class="p-6 rounded-[16px] bg-white border border-[#dededc] flex flex-col gap-2.5 [&_svg]:w-6 [&_svg]:h-6 [&_svg]:text-[#b51f24]">
              <PrimeIcon name="chart" />
              <h3 class="text-[1.04rem] font-bold text-[#1d1918] mt-1">The bigger picture</h3>
              <p class="text-[0.9rem] leading-[1.55] text-[#707074]">
                Bring the details together for a clearer view of your business.
              </p>
            </article>
          </div>

          <section class="p-4 sm:p-6 rounded-[16px] bg-white border border-[#dededc]">
            <h3 class="text-[1.02rem] font-bold text-[#1d1918] mb-4">Your signed-in account</h3>
            <dl class="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div class="min-w-0">
                <dt class="text-[0.72rem] font-bold tracking-[0.08em] text-[#707074] uppercase mb-1.5">Name</dt>
                <dd class="flex items-center gap-3 min-h-[44px] text-[0.94rem] font-semibold text-[#1d1918]">
                  <ProfileAvatar :name="user?.name" :picture="user?.picture" :size="44" />
                  <span class="min-w-0 [overflow-wrap:anywhere]">{{ user?.name }}</span>
                </dd>
              </div>
              <div>
                <dt class="text-[0.72rem] font-bold tracking-[0.08em] text-[#707074] uppercase mb-1.5">Email address</dt>
                <dd class="text-[0.94rem] font-semibold text-[#1d1918] break-all">{{ user?.email }}</dd>
              </div>
              <div>
                <dt class="text-[0.72rem] font-bold tracking-[0.08em] text-[#707074] uppercase mb-1.5">Sign-in provider</dt>
                <dd class="text-[0.94rem] font-semibold text-[#1d1918]">Google</dd>
              </div>
            </dl>
          </section>
        </template>

        <InventoryCatalog v-else-if="activeTab === 'Inventory'" />
        <RolesManager v-else-if="activeTab === 'Roles'" />

        <section
          v-else-if="activeTab === 'Sales'"
          class="py-16 px-6 rounded-[16px] bg-white border border-dashed border-[#dededc] text-center flex flex-col items-center gap-2.5 [&_svg]:w-9 [&_svg]:h-9 [&_svg]:text-[#b51f24]"
        >
          <PrimeIcon name="receipt" />
          <h2 class="text-[1.22rem] font-extrabold text-[#1d1918]">Your sales story starts here.</h2>
          <p class="text-[0.94rem] text-[#707074]">No sales data source has been connected to this workspace yet.</p>
          <span class="mt-1 px-3 py-1 rounded-full bg-[#f4dede] text-[#b51f24] text-[0.76rem] font-bold">
            Workspace introduction
          </span>
        </section>
      </main>
    </div>
  </div>
</template>
