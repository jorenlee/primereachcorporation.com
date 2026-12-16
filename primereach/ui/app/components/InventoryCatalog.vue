<script setup lang="ts">
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'

type Unit = { id: number; code: string; pieces_per_unit: number; price: string }
type Product = {
  id: number
  sku: string
  name: string
  principal_name: string
  brand_name: string
  packaging: string
  image_url: string
  last_delivery_date: string | null
  is_new: boolean
  is_promo: boolean
  stock_on_hand: number
  is_low_stock: boolean
  units: Unit[]
}
type Option = { id: number; name: string; code?: string }
type Page<T> = { count: number; next: string | null; previous: string | null; results: T[] }

const search = ref('')
const debouncedSearch = ref('')
const filters = reactive({ principal: '', category: '', brand: '', status: '', ordering: 'name' })
const page = ref(1)
let searchTimer: ReturnType<typeof setTimeout>
watch(search, (value) => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    debouncedSearch.value = value.trim()
  }, 300)
})
onBeforeUnmount(() => clearTimeout(searchTimer))
watch(
  [debouncedSearch, () => ({ ...filters })],
  () => {
    page.value = 1
  },
  { flush: 'sync' },
)

const query = computed(() => ({
  is_active: 'true',
  ordering: filters.ordering,
  page: page.value,
  ...(debouncedSearch.value ? { search: debouncedSearch.value } : {}),
  ...(filters.principal ? { principal: filters.principal } : {}),
  ...(filters.category ? { category: filters.category } : {}),
  ...(filters.brand ? { brand: filters.brand } : {}),
  ...(filters.status ? { [filters.status]: 'true' } : {}),
}))
const { data, status, error, refresh } = useFetch<Page<Product>>('/api/inventory/products', {
  query,
  server: false,
  lazy: true,
})
const {
  data: principals,
  error: principalError,
  refresh: refreshPrincipals,
} = useFetch<Page<Option>>('/api/inventory/principals', { server: false, lazy: true })
const {
  data: categories,
  error: categoryError,
  refresh: refreshCategories,
} = useFetch<Page<Option>>('/api/inventory/categories', { server: false, lazy: true })
const {
  data: brands,
  error: brandError,
  refresh: refreshBrands,
} = useFetch<Page<Option>>('/api/inventory/brands', { server: false, lazy: true })

const products = computed(() => data.value?.results || [])
const loading = computed(() => status.value === 'pending' || status.value === 'idle')
const optionError = computed(() => principalError.value || categoryError.value || brandError.value)
const selectedUnits = reactive<Record<number, number>>({})
const failedImages = reactive<Record<number, boolean>>({})

const money = new Intl.NumberFormat('en-PH', { style: 'currency', currency: 'PHP' })
const number = new Intl.NumberFormat('en-PH')
const dateFormat = new Intl.DateTimeFormat('en-PH', {
  month: 'short',
  day: 'numeric',
  year: 'numeric',
  timeZone: 'Asia/Manila',
})

const unitFor = (product: Product) =>
  product.units.find((unit) => unit.id === selectedUnits[product.id]) ||
  product.units[product.units.length - 1]
const deliveryDate = (value: string | null) =>
  value ? dateFormat.format(new Date(`${value}T00:00:00+08:00`)) : 'No delivery recorded'

function clearFilters() {
  search.value = ''
  debouncedSearch.value = ''
  Object.assign(filters, { principal: '', category: '', brand: '', status: '', ordering: 'name' })
  page.value = 1
}

async function reload() {
  await Promise.all([refresh(), refreshPrincipals(), refreshCategories(), refreshBrands()])
}
</script>

<template>
  <section
    class="min-w-0 bg-white border border-[#dededc] rounded-[12px] overflow-hidden text-[#1d1918]"
    aria-label="SKU inventory catalog"
  >
    <div class="flex flex-wrap items-center justify-between gap-3 px-4 sm:px-7 py-4 sm:py-6">
      <div class="min-w-0">
        <span class="block font-mono text-[10px] tracking-[1.7px] text-[#707074] uppercase">PRODUCT DIRECTORY</span>
        <h2 class="flex flex-wrap items-center gap-2.5 my-1.5 text-[22px] sm:text-[24px] font-bold tracking-[-0.03em] text-[#1d1918]">
          SKU catalog
          <span
            v-if="data && !error"
            class="text-[11px] font-bold tracking-normal bg-[#f4dede] text-[#b51f24] px-2 py-1 rounded-[5px]"
          >
            {{ data.count }}
          </span>
        </h2>
        <p class="text-[12px] sm:text-[13px] text-[#707074] leading-[1.6] max-w-[200px] sm:max-w-none">
          Browse products, pack prices, and available stock.
        </p>
      </div>
      <button
        type="button"
        class="inline-flex items-center gap-1.5 border border-[#dededc] px-2.5 sm:px-3.5 py-2 rounded-[6px] bg-white text-[11px] sm:text-[12px] font-semibold text-[#1d1918] hover:border-[#b51f24] hover:text-[#b51f24] disabled:opacity-40 disabled:cursor-default transition-colors shrink-0"
        :disabled="loading"
        @click="reload"
      >
        <span class="text-[18px] leading-4" aria-hidden="true">↻</span>
        Refresh
      </button>
    </div>

    <div class="flex flex-wrap gap-2 px-4 sm:px-7 pb-4" role="group" aria-label="Filter by principal">
      <button
        type="button"
        :class="[
          'whitespace-nowrap text-[11px] font-semibold border rounded-[6px] px-3 py-1.5 transition-colors',
          !filters.principal
            ? 'bg-[#b51f24] border-[#b51f24] text-white'
            : 'bg-white border-[#dededc] text-[#707074] hover:border-[#b51f24] hover:text-[#1d1918]',
        ]"
        :aria-pressed="!filters.principal"
        @click="filters.principal = ''"
      >
        All principals
      </button>
      <button
        v-for="principal in principals?.results"
        :key="principal.id"
        type="button"
        :class="[
          'whitespace-nowrap text-[11px] font-semibold border rounded-[6px] px-3 py-1.5 transition-colors',
          filters.principal === String(principal.id)
            ? 'bg-[#b51f24] border-[#b51f24] text-white'
            : 'bg-white border-[#dededc] text-[#707074] hover:border-[#b51f24] hover:text-[#1d1918]',
        ]"
        :aria-pressed="filters.principal === String(principal.id)"
        @click="filters.principal = String(principal.id)"
      >
        {{ principal.code || principal.name }}
      </button>
    </div>

    <div class="grid grid-cols-1 min-[360px]:grid-cols-2 sm:grid-cols-3 xl:grid-cols-[minmax(180px,1.7fr)_repeat(3,minmax(0,1fr))] gap-2.5 px-4 sm:px-7 py-4 bg-[#faf9f8] border-y border-[#ecece9]">
      <label class="min-[360px]:col-span-2 sm:col-span-3 xl:col-span-1 min-w-0 flex items-center gap-2.5 px-3 min-h-11 border border-[#dededc] bg-white rounded-[6px] text-[12px] text-[#707074] focus-within:outline-2 focus-within:outline-[#b51f24] focus-within:outline-offset-2 [&_svg]:w-4 [&_svg]:h-4 [&_svg]:shrink-0 [&_svg]:text-[#8a8a8e]">
        <PrimeIcon name="search" />
        <span class="sr-only">Search products</span>
        <input
          v-model="search"
          type="search"
          class="w-full min-w-0 bg-transparent outline-none text-[12px] text-[#1d1918] placeholder:text-[#8a8a8e]"
          placeholder="Search SKU, product, or brand…"
        />
      </label>

      <label class="min-w-0">
        <span class="sr-only">Category</span>
        <select
          v-model="filters.category"
          class="w-full h-[39px] px-2.5 border border-[#dededc] bg-white rounded-[6px] text-[12px] text-[#1d1918]"
        >
          <option value="">All categories</option>
          <option v-for="category in categories?.results" :key="category.id" :value="String(category.id)">
            {{ category.name }}
          </option>
        </select>
      </label>

      <label class="min-w-0">
        <span class="sr-only">Brand</span>
        <select
          v-model="filters.brand"
          class="w-full h-[39px] px-2.5 border border-[#dededc] bg-white rounded-[6px] text-[12px] text-[#1d1918]"
        >
          <option value="">All brands</option>
          <option v-for="brand in brands?.results" :key="brand.id" :value="String(brand.id)">
            {{ brand.name }}
          </option>
        </select>
      </label>

      <label class="min-[360px]:col-span-2 sm:col-span-1 min-w-0">
        <span class="sr-only">Product status</span>
        <select
          v-model="filters.status"
          class="w-full h-[39px] px-2.5 border border-[#dededc] bg-white rounded-[6px] text-[12px] text-[#1d1918]"
        >
          <option value="">All products</option>
          <option value="is_new">New arrivals</option>
          <option value="is_promo">Promotions</option>
          <option value="low_stock">Low stock</option>
        </select>
      </label>
    </div>

    <div class="px-4 sm:px-7 py-3 flex flex-wrap items-center justify-between gap-x-4 gap-y-1 text-[12px] text-[#707074]">
      <p role="status" aria-live="polite">
        {{
          loading
            ? 'Loading inventory…'
            : error
              ? 'Connection unavailable'
              : `${number.format(data?.count || 0)} products found`
        }}
      </p>
      <label class="min-w-0 flex flex-wrap items-center gap-2">
        Sort by
        <select
          v-model="filters.ordering"
          class="min-w-0 text-[12px] font-semibold text-[#1d1918] bg-transparent max-w-full sm:max-w-[160px]"
        >
          <option value="name">Product name</option>
          <option value="sku">SKU code</option>
          <option value="stock_on_hand">Stock: low to high</option>
          <option value="-last_delivery_date">Latest delivery</option>
        </select>
      </label>
    </div>

    <div v-if="optionError && !error" class="px-4 sm:px-7 py-2.5 text-[12px] text-[#a87931] bg-[#fcf4e7]" role="alert">
      Some filters could not be loaded.
      <button type="button" class="text-[12px] text-[#b51f24] underline ml-1" @click="reload">Try again</button>
    </div>

    <div
      v-if="error"
      class="min-h-[280px] flex flex-col items-center justify-center gap-4 text-center p-8 [&_svg]:w-8 [&_svg]:h-8 [&_svg]:text-[#b51f24]"
      role="alert"
    >
      <PrimeIcon name="box" />
      <h3 class="text-[18px] font-bold tracking-[-0.02em] text-[#1d1918]">Inventory is unavailable</h3>
      <p class="text-[13px] text-[#707074] leading-[1.6]">
        We could not load your products. Please try again in a moment.
      </p>
      <button type="button" class="text-[12px] font-semibold text-[#b51f24] underline" @click="reload">
        Try again
      </button>
    </div>

    <div
      v-else-if="loading"
      class="min-h-[280px] flex flex-col items-center justify-center gap-4 text-center p-8"
      role="status"
    >
      <span
        class="w-[26px] h-[26px] rounded-full border-2 border-[#f4dede] border-t-[#b51f24] animate-spin motion-reduce:animate-none"
        aria-hidden="true"
      />
      <p class="text-[13px] text-[#707074]">Loading your SKU catalog…</p>
    </div>

    <div
      v-else-if="!products.length"
      class="min-h-[280px] flex flex-col items-center justify-center gap-4 text-center p-8 [&_svg]:w-8 [&_svg]:h-8 [&_svg]:text-[#b51f24]"
    >
      <PrimeIcon name="search" />
      <h3 class="text-[18px] font-bold tracking-[-0.02em] text-[#1d1918]">No products found</h3>
      <p class="text-[13px] text-[#707074] leading-[1.6]">Try a different search or clear your filters.</p>
      <button type="button" class="text-[12px] font-semibold text-[#b51f24] underline" @click="clearFilters">
        Clear filters
      </button>
    </div>

    <div v-else class="relative min-w-0 overflow-x-auto">
      <table class="mobile-record-table inventory-table w-full border-collapse text-left whitespace-nowrap" aria-label="Products">
        <caption class="sr-only">
          Products with SKU, available pieces, pack prices in Philippine pesos, and last delivery dates
        </caption>
        <thead>
          <tr class="font-mono text-[10px] tracking-[0.6px] text-[#707074] bg-[#fbfbfa] border-y border-[#ecece9]">
            <th scope="col" class="font-normal py-3 pr-5 pl-4 sm:pl-7">PRODUCT / SKU</th>
            <th scope="col" class="font-normal py-3 px-5">BRAND</th>
            <th scope="col" class="font-normal py-3 px-5">AVAILABLE STOCK</th>
            <th scope="col" class="font-normal py-3 px-5">UNIT PRICE</th>
            <th scope="col" class="font-normal py-3 px-5">LAST DELIVERY</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="product in products" :key="product.id" class="border-b border-[#ecece9] text-[13px]">
            <td class="record-heading py-4 pr-5 pl-4 sm:pl-7">
              <div class="flex items-center gap-3 min-w-0 md:min-w-[285px] whitespace-normal">
                <img
                  :src="failedImages[product.id] ? '/no-image.svg' : product.image_url || '/no-image.svg'"
                  alt=""
                  width="66"
                  height="66"
                  loading="lazy"
                  class="w-[54px] h-[60px] sm:w-[66px] sm:h-[66px] object-contain shrink-0 border border-[#ecece9] rounded-[6px] bg-[#fafafa]"
                  @error="failedImages[product.id] = true"
                />
                <div class="min-w-0 [overflow-wrap:anywhere]">
                  <div class="flex items-center flex-wrap gap-1.5 text-[12px] sm:text-[13px] font-semibold leading-[1.5] text-[#1d1918]">
                    {{ product.name }}
                    <span
                      v-if="product.is_new"
                      class="text-[8px] tracking-[0.5px] leading-none px-1.5 py-1 rounded-[3px] font-bold bg-[#eaf0f9] text-[#4a73a3]"
                    >
                      NEW
                    </span>
                    <span
                      v-if="product.is_promo"
                      class="text-[8px] tracking-[0.5px] leading-none px-1.5 py-1 rounded-[3px] font-bold bg-[#fce9ed] text-[#b84c66]"
                    >
                      PROMO
                    </span>
                  </div>
                  <span class="block font-mono text-[11px] text-[#9b7374] mt-0.5">{{ product.sku }}</span>
                  <small class="block text-[#707074] text-[11px] mt-0.5">
                    {{ product.packaging || 'Packaging not specified' }}
                  </small>
                </div>
              </div>
            </td>

            <td data-label="Brand" class="record-wide py-4 px-5 text-[#707074]">{{ product.brand_name || 'No brand specified' }}</td>

            <td data-label="Available stock" class="py-4 px-5">
              <strong class="block text-[14px] font-bold text-[#1d1918] tabular-nums">
                {{ number.format(product.stock_on_hand) }}
                <small class="text-[11px] font-normal text-[#707074]">pcs</small>
              </strong>
              <span
                :class="[
                  'inline-block text-[10px] font-semibold mt-1.5 px-2 py-0.5 rounded-[4px]',
                  product.stock_on_hand === 0
                    ? 'bg-[#fbeef0] text-[#b44b52]'
                    : product.is_low_stock
                      ? 'bg-[#fcf4e7] text-[#a87931]'
                      : 'bg-[#eef5ef] text-[#52785e]',
                ]"
              >
                {{ product.stock_on_hand === 0 ? 'Out of stock' : product.is_low_stock ? 'Low stock' : 'In stock' }}
              </span>
            </td>

            <td data-label="Unit price" class="py-4 px-5">
              <template v-if="unitFor(product)">
                <strong class="block text-[13px] font-bold text-[#1d1918] tabular-nums">
                  {{ money.format(Number(unitFor(product).price)) }}
                </strong>
                <select
                  class="block w-full text-[11px] mt-1.5 text-[#707074] bg-transparent max-w-[145px]"
                  :value="unitFor(product).id"
                  :aria-label="`Price unit for ${product.sku}`"
                  @change="selectedUnits[product.id] = Number(($event.target as HTMLSelectElement).value)"
                >
                  <option v-for="unit in product.units" :key="unit.id" :value="unit.id">
                    {{ unit.code }} · {{ number.format(unit.pieces_per_unit) }} pcs
                  </option>
                </select>
              </template>
              <span v-else class="text-[11px] text-[#707074]">No price set</span>
            </td>

            <td data-label="Last delivery" class="record-wide py-4 px-5 text-[11px] text-[#707074]">
              {{ deliveryDate(product.last_delivery_date) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <footer
      v-if="data && !error && !loading"
      class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 px-4 sm:px-7 py-4 text-[11px] text-[#707074]"
    >
      <p>Stock is shown in pieces. Prices are in PHP.</p>
      <div class="w-full sm:w-auto flex flex-wrap items-center justify-between sm:justify-start gap-2 sm:gap-3">
        <button
          type="button"
          class="px-2.5 py-1.5 border border-[#dededc] rounded-[5px] text-[#1d1918] hover:border-[#b51f24] disabled:opacity-40 disabled:cursor-default transition-colors"
          :disabled="!data.previous"
          @click="page--"
        >
          Previous
        </button>
        <span>Page {{ page }}</span>
        <button
          type="button"
          class="px-2.5 py-1.5 border border-[#dededc] rounded-[5px] text-[#1d1918] hover:border-[#b51f24] disabled:opacity-40 disabled:cursor-default transition-colors"
          :disabled="!data.next"
          @click="page++"
        >
          Next
        </button>
      </div>
    </footer>
  </section>
</template>
