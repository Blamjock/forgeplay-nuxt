import { joinURL } from 'ufo'

/** Prefix a site path with app.baseURL (works under /test/ etc.). */
export function appPath(path: string) {
  const base = useRuntimeConfig().app.baseURL || '/'
  const normalized = path.startsWith('/') ? path.slice(1) : path
  return joinURL(base, normalized)
}

/**
 * Image paths for NuxtImg (alias `/games` → `/images/games`).
 * Do NOT prefix baseURL here — @nuxt/image applies app.baseURL itself.
 */
export function gameAssetSrc(gameId?: string | null, asset?: string | null) {
  if (!gameId || !asset) return undefined
  return `/games/${gameId}${asset}`
}

/** Raw video URLs under public/images/games (no Nuxt Image). Needs baseURL. */
export function gameVideoSrc(gameId?: string | null, asset?: string | null) {
  if (!gameId || !asset) return undefined
  return appPath(`/images/games/${gameId}${asset}`)
}
