<script setup>
import { computed, ref } from 'vue'

const activeTab = ref('Overview')
const period = ref('Week')
const weekly = [35, 53, 42, 72, 58, 88, 76]
const monthly = [48, 40, 67, 52, 80, 69, 93]
const bars = computed(() => (period.value === 'Week' ? weekly : monthly))

const products = [
  { code: 'PR-1024', name: 'Butter Cream Biscuits', category: 'Biscuits', stock: 124, price: '₱850', color: 'red' },
  { code: 'PR-2048', name: 'Crispy Cheese Crackers', category: 'Snacks', stock: 86, price: '₱350', color: 'black' },
  { code: 'PR-3062', name: 'Assorted Wafer Pack', category: 'Biscuits', stock: 8, price: '₱450', color: 'gray' },
]

const swatchClasses = {
  red: 'bg-[#f4dede] text-[#b51f24]',
  black: 'bg-[#ebeae8] text-[#1d1918]',
  gray: 'bg-[#f0f0ee] text-[#707074]',
}
</script>

<template>
  <div
    class="min-w-0 grid grid-cols-[minmax(0,1fr)] sm:grid-cols-[54px_minmax(0,1fr)] bg-white border border-[#dededc] rounded-[18px] overflow-hidden shadow-[0_24px_60px_-28px_rgba(29,25,24,0.22),0_4px_14px_-6px_rgba(29,25,24,0.06)] transition-transform duration-300 xl:[transform:perspective(1500px)_rotateY(-4deg)_rotateZ(1deg)] xl:hover:[transform:none]"
    aria-label="Interactive workspace preview with illustrative data"
  >
    <aside class="flex flex-row sm:flex-col items-center justify-between sm:justify-start gap-2.5 p-2.5 sm:py-3.5 sm:px-2 bg-[#1d1918] text-white">
      <span class="grid place-items-center w-8 h-8 rounded-[9px] bg-[#2c2725] border border-white/10 text-[0.76rem] font-extrabold tracking-tight text-white shrink-0">
        PRC
      </span>

      <div class="flex flex-row sm:flex-col items-center gap-2 sm:mt-2">
        <button
          v-for="tab in ['Overview', 'Inventory', 'Sales']"
          :key="tab"
          :class="[
            'grid place-items-center w-11 h-11 sm:w-9 sm:h-9 shrink-0 rounded-[10px] transition-colors [&_svg]:w-[17px] [&_svg]:h-[17px]',
            activeTab === tab
              ? 'bg-[#b51f24] text-white shadow-[0_6px_14px_-6px_rgba(181,31,36,0.7)]'
              : 'text-[#a3a09e] hover:bg-white/10 hover:text-white',
          ]"
          :aria-label="`Preview ${tab.toLowerCase()}`"
          :aria-pressed="activeTab === tab"
          @click="activeTab = tab"
        >
          <PrimeIcon :name="tab === 'Overview' ? 'grid' : tab === 'Inventory' ? 'box' : 'chart'" />
        </button>
      </div>

      <span class="hidden sm:grid place-items-center mt-auto w-8 h-8 rounded-full bg-[#2c2725] text-[0.68rem] font-bold text-[#d4d2d0]">
        PR
      </span>
    </aside>

    <div class="flex flex-col min-w-0 bg-[#fbfbfa]">
      <header class="flex items-center justify-between px-4 sm:px-5 h-[44px] bg-white border-b border-[#ecece9] text-[0.78rem] font-semibold text-[#1d1918]">
        <span>Workspace <span class="text-[#707074] font-medium">/ {{ activeTab }}</span></span>
        <span class="px-2 py-0.5 rounded-full bg-[#f4dede] text-[#b51f24] text-[0.66rem] font-bold tracking-[0.08em]">
          DEMO
        </span>
      </header>

      <div class="p-3 min-[360px]:p-4 sm:p-5 flex flex-col gap-3.5">
        <div class="flex items-center justify-between gap-3">
          <div>
            <span class="block text-[0.64rem] font-bold tracking-[0.14em] text-[#707074] uppercase">
              THE BIG PICTURE
            </span>
            <h3 class="mt-0.5 text-[1.06rem] font-bold tracking-[-0.02em] text-[#1d1918]">
              {{ activeTab === 'Overview' ? 'Business overview' : activeTab === 'Inventory' ? 'Your inventory' : 'Sales performance' }}
            </h3>
          </div>
          <span class="grid place-items-center w-8 h-8 rounded-full bg-[#f4dede] text-[#b51f24] text-[0.7rem] font-bold shrink-0">
            PR
          </span>
        </div>

        <div class="grid grid-cols-1 min-[420px]:grid-cols-2 gap-2.5">
          <div class="bg-white border border-[#ecece9] rounded-[12px] p-3">
            <span class="block text-[0.72rem] font-medium text-[#707074]">
              {{ activeTab === 'Inventory' ? 'Total products' : 'Total sales' }}
            </span>
            <strong class="block mt-1 text-[1.16rem] font-extrabold tracking-[-0.03em] text-[#1d1918]">
              {{ activeTab === 'Inventory' ? '248' : period === 'Week' ? '₱128,450' : '₱486,200' }}
            </strong>
            <small class="mt-1 inline-flex items-center gap-1 text-[0.7rem] font-semibold text-[#16794c] [&_svg]:w-[13px] [&_svg]:h-[13px]">
              <PrimeIcon name="trend" />
              {{ activeTab === 'Inventory' ? 'Across 6 categories' : '12.8% this period' }}
            </small>
          </div>

          <div class="bg-white border border-[#ecece9] rounded-[12px] p-3">
            <span class="block text-[0.72rem] font-medium text-[#707074]">
              {{ activeTab === 'Sales' ? 'Orders completed' : 'Items in stock' }}
            </span>
            <strong class="block mt-1 text-[1.16rem] font-extrabold tracking-[-0.03em] text-[#1d1918]">
              {{ activeTab === 'Sales' ? '186' : '1,842' }}
            </strong>
            <small class="mt-1 block text-[0.7rem] font-medium text-[#707074]">
              {{ activeTab === 'Sales' ? 'Illustrative transactions' : 'Products ready to move' }}
            </small>
          </div>
        </div>

        <section v-if="activeTab !== 'Inventory'" class="bg-white border border-[#ecece9] rounded-[12px] p-3.5">
          <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
            <h4 class="text-[0.82rem] font-bold text-[#1d1918]">Sales overview</h4>
            <div class="inline-flex p-0.5 rounded-[8px] bg-[#f3f3f0] border border-[#e6e6e2]" aria-label="Preview sales period">
              <button
                v-for="item in ['Week', 'Month']"
                :key="item"
                :aria-pressed="period === item"
                :class="[
                  'px-2.5 py-1 rounded-[6px] text-[0.7rem] font-semibold transition-colors',
                  period === item ? 'bg-white text-[#1d1918] shadow-xs' : 'text-[#707074] hover:text-[#1d1918]',
                ]"
                @click="period = item"
              >
                {{ item }}
              </button>
            </div>
          </div>

          <div class="grid grid-cols-[34px_1fr] gap-2 items-end">
            <div class="h-[92px] pb-5 flex flex-col justify-between text-[0.64rem] font-medium text-[#8a8a8e]">
              <span>₱30k</span>
              <span>₱20k</span>
              <span>₱10k</span>
              <span>₱0</span>
            </div>

            <div class="grid grid-cols-7 gap-1.5 items-end h-[92px]">
              <div v-for="(bar, i) in bars" :key="i" class="flex flex-col items-center gap-1 h-full justify-end">
                <div class="w-full h-[72px] rounded-md bg-[#f5f5f3] flex items-end overflow-hidden p-0.5">
                  <span
                    :style="{ height: `${bar}%` }"
                    :class="[
                      'block w-full rounded-[4px] transition-[height] duration-300',
                      i === 5 ? 'bg-[#b51f24]' : 'bg-[#1d1918]/80',
                    ]"
                  />
                </div>
                <span class="text-[0.64rem] font-semibold text-[#707074]">
                  {{ period === 'Week' ? ['M', 'T', 'W', 'T', 'F', 'S', 'S'][i] : ['1', '5', '10', '15', '20', '25', '30'][i] }}
                </span>
              </div>
            </div>
          </div>
        </section>

        <section class="bg-white border border-[#ecece9] rounded-[12px] p-3.5">
          <div class="flex flex-wrap items-center justify-between gap-2 mb-2.5">
            <h4 class="text-[0.82rem] font-bold text-[#1d1918]">
              {{ activeTab === 'Sales' ? 'Recent sales' : 'Stock at a glance' }}
            </h4>
            <span class="text-[0.68rem] font-medium text-[#707074]">
              {{ activeTab === 'Sales' ? 'Sample orders' : 'Sample inventory' }}
            </span>
          </div>

          <div class="grid grid-cols-[minmax(0,1fr)_minmax(44px,0.45fr)_minmax(64px,0.65fr)] gap-1.5 sm:gap-2 pb-1.5 border-b border-[#ecece9] text-[0.6rem] sm:text-[0.64rem] font-bold tracking-[0.06em] text-[#707074] uppercase">
            <span>PRODUCT</span>
            <span>{{ activeTab === 'Sales' ? 'AMOUNT' : 'STOCK' }}</span>
            <span>STATUS</span>
          </div>

          <div
            v-for="product in products"
            :key="product.code"
            class="grid grid-cols-[minmax(0,1fr)_minmax(44px,0.45fr)_minmax(64px,0.65fr)] gap-1.5 sm:gap-2 items-center py-2 border-b last:border-b-0 border-[#f2f2ef] text-[0.72rem] sm:text-[0.76rem]"
          >
            <div class="flex items-center gap-2 min-w-0">
              <span
                :class="[
                  'hidden min-[400px]:grid place-items-center w-7 h-7 rounded-[7px] shrink-0 [&_svg]:w-[14px] [&_svg]:h-[14px]',
                  swatchClasses[product.color] || swatchClasses.gray,
                ]"
              >
                <PrimeIcon :name="product.category === 'Biscuits' ? 'layers' : 'box'" />
              </span>
              <div class="min-w-0">
                <strong class="block font-semibold text-[#1d1918] text-[0.72rem] sm:text-[0.76rem] [overflow-wrap:anywhere]">
                  {{ product.name }}
                </strong>
                <small class="block text-[0.66rem] text-[#707074]">{{ product.code }}</small>
              </div>
            </div>

            <span class="font-semibold text-[#1d1918] tabular-nums">
              {{ activeTab === 'Sales' ? product.price : product.stock }}
            </span>

            <span
              :class="[
                'inline-flex max-w-full justify-self-start px-1.5 sm:px-2 py-0.5 rounded-full text-[0.6rem] sm:text-[0.66rem] font-bold',
                product.stock < 10 && activeTab !== 'Sales'
                  ? 'bg-[#f4dede] text-[#b51f24]'
                  : 'bg-[#e7f6ee] text-[#16794c]',
              ]"
            >
              {{ activeTab === 'Sales' ? 'Completed' : product.stock < 10 ? 'Low stock' : 'In stock' }}
            </span>
          </div>
        </section>

        <div class="text-center text-[0.7rem] font-medium text-[#707074]">
          Illustrative data. Explore the tabs to take a look around.
        </div>
      </div>
    </div>
  </div>
</template>
