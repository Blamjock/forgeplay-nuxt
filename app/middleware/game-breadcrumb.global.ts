/**
 * Breadcrumbs render in app.vue before the game page setup runs.
 * Set the current label here so the static HTML and the hydrated page
 * use the same game name, including small words such as "of".
 */
export default defineNuxtRouteMiddleware(async (to) => {
  const label = useState<string | null>('breadcrumb-current-label', () => null)
  const path = to.path.endsWith('/') || to.path === '/' ? to.path : `${to.path}/`

  if (!path.startsWith('/games/') || path === '/games/') {
    label.value = null
    return
  }

  const game = await queryCollection('games').path(path).first()
  label.value = game?.name ?? null
})
