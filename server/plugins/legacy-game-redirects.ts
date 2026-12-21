import { rm } from 'node:fs/promises'
import { join } from 'node:path'

const LEGACY_GAME_SLUGS = ['laser-chickens', 'last-whisper'] as const

/**
 * Static generate cannot emit HTTP 301. If Nitro still writes a meta-refresh
 * page for an old game slug, remove it so LiteSpeed/.htaccess can answer 301.
 */
export default defineNitroPlugin((nitro) => {
  nitro.hooks.hook('prerender:done', async () => {
    const publicDir = nitro.options.output.publicDir
    await Promise.all(
      LEGACY_GAME_SLUGS.map((slug) =>
        rm(join(publicDir, 'games', slug), { recursive: true, force: true }),
      ),
    )
  })
})
