// https://nuxt.com/docs/api/configuration/nuxt-config
import tailwindcss from "@tailwindcss/vite"
import { createResolver } from 'nuxt/kit'

const { resolve } = createResolver(import.meta.url)

export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  experimental: {
    payloadExtraction: false,
    defaults: {
      // Apache DirectoryIndex serves …/index.html for /games/, /about/, etc.
      nuxtLink: {
        trailingSlash: 'append',
      },
    },
  },
  image: {
    // Netlify Image CDN in Netlify CI; IPX locally (ipxStatic when running `nuxt generate`)
    provider: process.env.NETLIFY ? 'netlify' : 'ipx',
    format: ['avif', 'webp'],
    alias: {
      games: '/images/games',
      team: '/images/team',
    }
  },
  vite: {
    plugins: [
      
      tailwindcss(), 
    ],
     optimizeDeps: {
      include: [
        '@vue/devtools-core',
        '@vue/devtools-kit',
        '@vueuse/core',
        'lucide-vue-next',
        'clsx',
        'tailwind-merge',
        'embla-carousel-vue',
        'embla-carousel-autoplay',
      ]
    }
  },
 fonts: {
    defaults: {
      weights: ['400 700'],
      styles: ['normal'],
      subsets: [
        'latin-ext',
        'latin',
      ]
    },
  },
  modules: [
   '@nuxt/content',
   '@nuxt/eslint',
   '@nuxt/fonts',
   '@nuxt/image',
   'nuxt-seo-utils',
   '@netlify/nuxt',
   '@nuxt/icon'
  ],
  css: [
    resolve('./app/assets/css/main.css'),
    resolve('./app/assets/css/components.css'),
    resolve('./app/assets/css/typography.css'),
  ],
  alias: {
    'assets': resolve('./app/assets'),
  },
  routeRules: {
    '/': { prerender: true },
    '/about': { prerender: true },
    '/contact': { prerender: true },
    '/privacy-policy': { prerender: true },
  },
  icon: {
    mode: 'css',
    cssLayer: 'base',
    serverBundle: {
      collections: ['pixelarticons']
    }
  },
  app: {
    // Deploy under a subfolder (e.g. Apache /test/) with: NUXT_APP_BASE_URL=/test/ npm run generate:subdir
    baseURL: (() => {
      const raw = process.env.NUXT_APP_BASE_URL || '/'
      return raw.endsWith('/') ? raw : `${raw}/`
    })(),
    pageTransition: { name: 'page', mode: 'out-in' },
    head: {
      title: 'ForgePlay Studio',
      meta: [
        { name: 'description', content: '' },
        { property: 'og:title', content: 'ForgePlay Studio' },
        { property: 'og:description', content: '' },
        { property: 'og:image', content: '' },
        { name: 'theme-color', content: '#040404' },
        { name: 'msapplication-TileColor', content: '#ffcc00' }
      ],
      link: [
        // Basic favicon
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' },
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
        // Standard sizes
        { rel: 'icon', type: 'image/png', sizes: '96x96', href: '/favicon-96x96.png' },
        
        
        // Apple devices
        { rel: 'apple-touch-icon', sizes: '180x180', href: '/apple-touch-icon.png' },
        
        // Android devices  
        { rel: 'icon', type: 'image/png', sizes: '192x192', href: '/android-chrome-192x192.png' },
        { rel: 'icon', type: 'image/png', sizes: '512x512', href: '/android-chrome-512x512.png' },
        
        // Web App Manifest
        { rel: 'manifest', href: '/site.webmanifest' }
      ]
    }
  },
  site: {
    url: 'https://forgeplay.studio/',
    name: 'ForgePlay Studio',
    trailingSlash: true,
  },
})