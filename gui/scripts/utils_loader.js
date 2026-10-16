import { LruCache } from "./utils_cache.js"

const base_url = "/data/"

const cache = new LruCache(10)
const missing = new LruCache(1000)

export async function loadMonth(time) {
    // get year and month
    const ym_str = typeof time === "string"
        ? time
        : `${time.getFullYear()}_${String(time.getMonth() + 1).padStart(2, "0")}`;

    // load json.gzip file
    const url = base_url + "/" + ym_str + ".json.gz"
    console.debug(`loading month ${ym_str}...`)
    return await loadGzipJson(url)
}

async function loadGzip(url) {
    // request file url
    const response = await fetch(url)
    if (!response.ok) {
        throw new Error(`Failed to load ${url}: ${response.status}`)
    }

    // check if gzip compressed
    const buffer = await response.arrayBuffer()
    const bytes = new Uint8Array(buffer)
    const isGzip = bytes.length >= 2 &&
        bytes[0] === 0x1f &&
        bytes[1] === 0x8b
    const stream = new Blob([buffer]).stream()

    // decompress if necessary and load 
    let result = isGzip ? stream.pipeThrough(new DecompressionStream('gzip')) : stream
    return await new Response(result).text()
}

async function loadGzipJson(url) {
    // try getting cached values
    if (cache.has(url)) {
        const stats = cache.stats()
        console.debug(`cache hit: ${url} (${stats.size}/${stats.max})`)
        return cache.get(url)
    }
    if (missing.has(url)) {
        const stats = missing.stats()
        console.debug(`missing cache hit: ${url} (${stats.size}/${stats.max})`)
        return null
    }

    // load and cache if not already cached
    try {
        const v = JSON.parse(await loadGzip(url))
        cache.set(url, v)
        const stats = cache.stats()
        console.debug(`cache miss: ${url} (${stats.size}/${stats.max})`)
        return v
    } catch {
        console.debug(`Failed to load ${url}, treating as missing`)
        missing.set(url, null)
        const stats = missing.stats()
        console.debug(`missing cache hit: ${url} (${stats.size}/${stats.max})`)
        return null
    }
}
