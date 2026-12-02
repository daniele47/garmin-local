import { LruCache } from "./utils_cache.js"
import { dateToYearMonth } from "./utils_time.js"

const base_url = "/data"

const cache = new LruCache(10)
const missing = new LruCache(1000)

export async function loadMonth(time) {
    // get year and month
    const ym_str = typeof time === "string" ? time : dateToYearMonth(time);

    // load json.gzip file
    const url = base_url + "/" + ym_str + ".json.gz"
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
        return cache.get(url)
    }
    if (missing.has(url)) {
        return null
    }

    // load and cache if not already cached
    try {
        const v = JSON.parse(await loadGzip(url))
        cache.set(url, v)
        return v
    } catch {
        missing.set(url, null)
        return null
    }
}
