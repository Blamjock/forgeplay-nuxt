import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../.output/public', import.meta.url))

function normalizeBase(raw = '/') {
  const withSlash = raw.endsWith('/') ? raw : `${raw}/`
  return withSlash.startsWith('/') ? withSlash : `/${withSlash}`
}

const baseURL = normalizeBase(process.env.NUXT_APP_BASE_URL || '/')
const isRootBase = baseURL === '/'

function walk(dir, acc = [], filter = (name) => name.endsWith('.html')) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name)
    if (statSync(p).isDirectory()) walk(p, acc, filter)
    else if (filter(name)) acc.push(p)
  }
  return acc
}

function prefixFor(file) {
  const relDir = relative(root, dirname(file)).replaceAll('\\', '/')
  const depth = relDir === '' ? 0 : relDir.split('/').length
  return depth === 0 ? '.' : Array.from({ length: depth }, () => '..').join('/')
}

/** Apache treats bare & in /_ipx/w_N&fit_cover/... as a query string → 404 */
function encodeIpxAmpersands(text) {
  return text.replace(/\/_ipx\/[^"'\\\s>`]*/g, (url) =>
    url.replace(/&amp;/gi, '&').replace(/&/g, '%26'),
  )
}

function relativizeAbsPath(urlPath, prefix) {
  if (!urlPath.startsWith('/') || urlPath.startsWith('//')) return urlPath
  // Do not rewrite site-absolute URLs that already include the deploy base (/test/...)
  if (!isRootBase && urlPath.startsWith(baseURL)) return urlPath
  return `${prefix}${urlPath}`
}

function relativizeSrcset(value, prefix) {
  return value
    .split(',')
    .map((part) => {
      const trimmed = part.trim()
      const m = trimmed.match(/^(\S+)(\s+.*)?$/)
      if (!m) return part
      const url = relativizeAbsPath(m[1], prefix)
      return `${url}${m[2] || ''}`
    })
    .join(', ')
}

function stripStylesheetCrossorigin(html) {
  return html.replace(/<link\b[^>]*rel=["']stylesheet["'][^>]*>/gi, (tag) =>
    tag.replace(/\s+crossorigin(?:="[^"]*")?/gi, ''),
  )
}

function relativizeHtml(html, prefix) {
  let out = html
    .replace(/\ssrcset=(")([^"]*)(")/g, (_, q1, value, q2) => {
      return ` srcset=${q1}${relativizeSrcset(value, prefix)}${q2}`
    })
    .replace(/\ssrcset=(')([^']*)(')/g, (_, q1, value, q2) => {
      return ` srcset=${q1}${relativizeSrcset(value, prefix)}${q2}`
    })
    .replace(/(href|src)=("|')(\/(?!\/)[^"']*)/g, (full, attr, quote, path) => {
      if (!isRootBase && path.startsWith(baseURL)) return full
      return `${attr}=${quote}${prefix}${path}`
    })
    .replace(/url\((['"]?)(\/(?!\/)[^)'"]*)/g, (full, quote, path) => {
      if (!isRootBase && path.startsWith(baseURL)) return full
      return `url(${quote}${prefix}${path}`
    })

  out = stripStylesheetCrossorigin(out)
  return encodeIpxAmpersands(out)
}

function encodeOnly(html) {
  return encodeIpxAmpersands(stripStylesheetCrossorigin(html))
}

function encodeIpxInBundles() {
  const nuxtDir = join(root, '_nuxt')
  if (!statSync(nuxtDir, { throwIfNoEntry: false })?.isDirectory()) return 0
  const files = walk(nuxtDir, [], (name) => name.endsWith('.js') || name.endsWith('.css'))
  let changed = 0
  for (const file of files) {
    const before = readFileSync(file, 'utf8')
    let after = encodeIpxAmpersands(before)
    // Nuxt Image joins IPX modifiers with "&" — Apache treats that as a query string.
    after = after
      .replace(/joinWith\?\?"&"/g, 'joinWith??"%26"')
      .replace(/joinWith\?\?'&'/g, "joinWith??'%26'")
    if (after !== before) {
      writeFileSync(file, after)
      changed++
    }
  }
  return changed
}

const files = walk(root)
for (const file of files) {
  const before = readFileSync(file, 'utf8')
  const after = isRootBase
    ? relativizeHtml(before, prefixFor(file))
    : encodeOnly(before)
  if (after !== before) writeFileSync(file, after)
}

const jsChanged = encodeIpxInBundles()
console.log(
  `baseURL=${baseURL} rootRelativize=${isRootBase}; processed ${files.length} HTML files; encoded IPX & in ${jsChanged} bundles`,
)
