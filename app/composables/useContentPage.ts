/**
 * Load a markdown content page by path, normalized for Apache trailing-slash URLs.
 * Keeps SSR payload keys stable (`/contact` not `/contact/`) to avoid hydration 404s.
 */
export async function useContentPage() {
  const route = useRoute()

  const contentPath = computed(() => route.path.replace(/\/+$/, '') || '/')

  const { data: page, pending, error, status, refresh } = await useAsyncData(
    () => contentPath.value,
    () => queryCollection('content').path(contentPath.value).first(),
    {
      watch: [contentPath],
      getCachedData(key, nuxtApp) {
        return nuxtApp.payload.data[key]
      },
    },
  )

  return { page, pending, error, status, refresh, contentPath }
}
