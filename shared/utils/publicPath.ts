/**
 * Canonical public path: trailing slash on every internal page URL,
 * matching Nuxt `trailingSlash`, canonical tags, and the sitemap.
 * Leaves `/`, hashes, and absolute URLs unchanged.
 */
export function publicPath(path: string | null | undefined): string {
  if (!path) return '/'
  if (/^(?:[a-z][a-z0-9+.-]*:|\/\/|#)/i.test(path)) return path

  const hashIndex = path.indexOf('#')
  const queryIndex = path.indexOf('?')
  let cut = path.length
  if (hashIndex >= 0) cut = Math.min(cut, hashIndex)
  if (queryIndex >= 0) cut = Math.min(cut, queryIndex)

  const pathname = path.slice(0, cut) || '/'
  const suffix = path.slice(cut)
  if (pathname === '/') return `/${suffix}`
  return `${pathname.endsWith('/') ? pathname : `${pathname}/`}${suffix}`
}
