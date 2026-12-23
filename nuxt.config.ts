// https://nuxt.com/docs/api/configuration/nuxt-config
import tailwindcss from "@tailwindcss/vite"
export default defineNuxtConfig({
  // @netlify/edge-functions-dev starts Deno with `deno eval --allow-scripts`,
  // which Deno rejects; the unhandled error restarts nuxt dev in a loop (HTTP 503).
  // This site has no Netlify Edge Functions, so disable local emulation.
  netlify: {
    edgeFunctions: { enabled: false },
  },
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  // Match LiteSpeed static hosting: directories are served as /path/ and bare /path 301s to /path/.
  trailingSlash: true,
  image: {
    // Netlify Image CDN only works on Netlify; use ipx for local/preview so NuxtImg loads.
    provider: process.env.NETLIFY ? 'netlify' : 'ipx',
    format: ['avif', 'webp'],
    quality: 80,
    alias: {
      games: '/images/games',
      team: '/images/team',
    }
  },
  vite: {
    plugins: [
      tailwindcss(),
    ],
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
   // Sitemap before Content so content collections can contribute URLs
   '@nuxtjs/sitemap',
   '@nuxtjs/robots',
   'nuxt-schema-org',
   'nuxt-seo-utils',
   '@nuxt/content',
   '@nuxt/eslint',
   '@nuxt/fonts',
   '@nuxt/image',
   'motion-v/nuxt',
   '@netlify/nuxt',
  ],
  css: [
    '@/assets/css/main.css',
    '@/assets/css/components.css',
    '@/assets/css/typography.css',
  ],
  routeRules: {
    '/': { prerender: true },
    '/about/': { prerender: true },
    '/contact/': { prerender: true },
    '/games/': { prerender: true },
    '/games/**': { prerender: true },
    // Keep 301s for `nuxt dev` / Node. Static generate cannot emit HTTP 301,
    // so skip writing meta-refresh HTML that would hide the host redirect.
    '/games/last-whisper': { redirect: { to: '/games/shadows-of-the-mountain/', statusCode: 301 }, prerender: false },
    '/games/last-whisper/': { redirect: { to: '/games/shadows-of-the-mountain/', statusCode: 301 }, prerender: false },
    '/games/laser-chickens': { redirect: { to: '/games/polltail/', statusCode: 301 }, prerender: false },
    '/games/laser-chickens/': { redirect: { to: '/games/polltail/', statusCode: 301 }, prerender: false },
    '/join-us': { redirect: { to: '/join-the-test/', statusCode: 301 }, prerender: false },
    '/join-us/': { redirect: { to: '/join-the-test/', statusCode: 301 }, prerender: false },
    '/join-the-test/': { prerender: true },
    '/privacy-policy/': { prerender: true },
  },
  site: {
    url: 'https://forgeplay.studio',
    name: 'ForgePlay Studio',
    description:
      'ForgePlay Studio creates purposeful video games that stimulate critical thinking, creativity, and deliver meaningful messages beyond entertainment.',
    defaultLocale: 'en',
    trailingSlash: true,
  },
  app: {
    pageTransition: { name: 'page', mode: 'out-in' },
    head: {
      htmlAttrs: {
        lang: 'en',
      },
      title: 'ForgePlay Studio',
      titleTemplate: '%s | ForgePlay Studio',
      meta: [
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
  seo: {
    meta: {
      description:
        'ForgePlay Studio creates purposeful video games that stimulate critical thinking, creativity, and deliver meaningful messages beyond entertainment.',
      ogSiteName: 'ForgePlay Studio',
      ogImage: '/android-chrome-512x512.png',
      twitterCard: 'summary_large_image',
    },
  },
  sitemap: {
    autoLastmod: true,
    // Avoid auto-discovered _ipx image locs (were double-escaped as &amp;amp; in XML).
    discoverImages: false,
    discoverVideos: false,
    exclude: [
      '/join-the-test',
      '/join-the-test/',
      '/200.html',
      '/404.html',
    ],
    sources: [
      '/api/__sitemap__/urls',
    ],
  },
  robots: {
    sitemap: 'https://forgeplay.studio/sitemap.xml',
    // Content SQL dumps and SPA shells are crawlable artifacts, not landing pages.
    disallow: [
      '/__nuxt_content',
      '/200.html',
      '/404.html',
    ],
  },
  schemaOrg: {
    identity: {
      type: 'Organization',
      name: 'ForgePlay Studio',
      url: 'https://forgeplay.studio',
      logo: '/android-chrome-512x512.png',
      sameAs: [
        'https://www.instagram.com/forgeplaystudio/',
        'https://forgeplay.itch.io/',
      ],
    },
  },
})
