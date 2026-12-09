const DEFAULT_OG_IMAGE = '/android-chrome-512x512.png'
const SITE_NAME = 'ForgePlay Studio'

export interface PageSeoOptions {
  title: string
  description: string
  image?: string | null
  type?: 'website' | 'article' | 'profile'
  /** When false, use the title as-is without the site name template. */
  useTitleTemplate?: boolean
  noindex?: boolean
}

/**
 * Shared page SEO helper: title, description, Open Graph, Twitter, and robots.
 * Canonical URLs are handled by nuxt-seo-utils via site.url.
 */
export function usePageSeo(options: PageSeoOptions) {
  const image = options.image || DEFAULT_OG_IMAGE
  const useTemplate = options.useTitleTemplate !== false

  useHead({
    title: options.title,
    titleTemplate: useTemplate ? `%s | ${SITE_NAME}` : '%s',
  })

  useSeoMeta({
    description: options.description,
    ogTitle: useTemplate ? `${options.title} | ${SITE_NAME}` : options.title,
    ogDescription: options.description,
    ogImage: image,
    ogType: options.type || 'website',
    ogSiteName: SITE_NAME,
    twitterCard: 'summary_large_image',
    twitterTitle: useTemplate ? `${options.title} | ${SITE_NAME}` : options.title,
    twitterDescription: options.description,
    twitterImage: image,
    robots: options.noindex ? 'noindex, nofollow' : 'index, follow',
  })
}

export const siteSeoDefaults = {
  name: SITE_NAME,
  description:
    'ForgePlay Studio creates purposeful video games that stimulate critical thinking, creativity, and deliver meaningful messages beyond entertainment.',
  defaultOgImage: DEFAULT_OG_IMAGE,
  sameAs: [
    'https://www.instagram.com/forgeplaystudio/',
    'https://forgeplay.itch.io/',
  ],
} as const
