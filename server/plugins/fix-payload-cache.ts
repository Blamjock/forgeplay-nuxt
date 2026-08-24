import { existsSync, lstatSync, mkdirSync, unlinkSync } from 'node:fs'
import { resolve } from 'node:path'

/**
 * Nuxt payload cache mounts at `.nuxt/cache/nuxt/payload` as a directory.
 * Stale generate/dev runs can leave a FILE there instead, causing ENOTDIR
 * when writing keys like `about-<hash>`. Repair on Nitro startup.
 */
export default defineNitroPlugin(() => {
  const payloadPath = resolve('.nuxt/cache/nuxt/payload')

  try {
    if (existsSync(payloadPath) && lstatSync(payloadPath).isFile()) {
      unlinkSync(payloadPath)
      mkdirSync(payloadPath, { recursive: true })
      return
    }

    if (!existsSync(payloadPath)) {
      mkdirSync(payloadPath, { recursive: true })
    }
  }
  catch {
    // Best-effort repair; Nitro will surface real I/O errors if they persist.
  }
})
