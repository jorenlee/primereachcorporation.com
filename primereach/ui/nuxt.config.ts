import tailwindcss from "@tailwindcss/vite";
export default defineNuxtConfig({
  compatibilityDate: "2025-07-15",
  devtools: { enabled: false },
  css: ['~/assets/css/main.css'],
  future: {
    compatibilityVersion: 4,
  },
  vite: {
    plugins: [
      tailwindcss(),
    ],
  },
  app: {
    head: {
      title: 'PrimeReach Corporation — Inventory & Sales',
      meta: [
        { name: 'description', content: 'A clearer view of your inventory, sales, and everyday business. Welcome to PrimeReach Corporation.' },
        { property: 'og:title', content: 'PrimeReach Corporation — Inventory & Sales' },
        { property: 'og:description', content: 'A clearer view of your inventory, sales, and everyday business. Welcome to PrimeReach Corporation.' },
        { property: 'og:image', content: 'https://fpstorage.sgp1.cdn.digitaloceanspaces.com/www.primereachcorporation.com/PrimeReachV2.png' },
        { name: 'twitter:card', content: 'summary_large_image' },
        { name: 'twitter:image', content: 'https://fpstorage.sgp1.cdn.digitaloceanspaces.com/www.primereachcorporation.com/PrimeReachV2.png' },
      ],
      link: [
        { rel: 'icon', type: 'image/png', href: 'https://fpstorage.sgp1.cdn.digitaloceanspaces.com/www.primereachcorporation.com/PrimeReachV2.png' },
      ],
    },
  },
  runtimeConfig: {
    inventoryApiBase: 'http://127.0.0.1:8000',
    inventoryApiToken: '',
    googleClientId: process.env.GOOGLE_CLIENT_ID || '',
    googleClientSecret: process.env.GOOGLE_CLIENT_SECRET || '',
    authSecret: process.env.AUTH_SECRET || '',
    authOrigin: process.env.AUTH_ORIGIN || '',
  },
  routeRules: {
    '/d': { headers: { 'cache-control': 'private, no-store' } },
    '/api/auth/**': { headers: { 'cache-control': 'no-store' } },
    '/api/inventory/**': { headers: { 'cache-control': 'private, no-store' } },
    '/api/roles/**': { headers: { 'cache-control': 'private, no-store' } },
  },
});
