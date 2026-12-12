import { queryCollection } from '@nuxt/content/server'
import { asSitemapUrl, defineSitemapEventHandler } from '#imports'

export default defineSitemapEventHandler(async (event) => {
  const games = await queryCollection(event, 'games')
    .select('path', 'name', 'game_id')
    .all()

  return games.map((game) => {
    const path = game.path?.endsWith('/') ? game.path : `${game.path}/`
    return asSitemapUrl({
      loc: path,
      // Game pages are primary landing destinations
      priority: 0.8,
      changefreq: 'weekly',
    })
  })
})
