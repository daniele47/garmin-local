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
    console.info(`loading month ${ym_str}...`)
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
        console.debug(`cache hit: ${url}`)
        return cache.get(url)
    }
    if (missing.has(url)) {
        console.debug(`missing cache hit: ${url}`)
        return null
    }

    // load and cache if not already cached
    try {
        const v = JSON.parse(await loadGzip(url))
        cache.set(url, v)
        return v
    } catch (e) {
        console.debug(`Failed to load ${url}, treating as missing`, e)
        missing.set(url, null)
        return null
    }
}
