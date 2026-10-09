export async function load_month(time = null, base_url = "/data/") {
    // get year and month
    const d = time ?? new Date()
    const ym_str = `${d.getFullYear()}_${String(d.getMonth() + 1).padStart(2, "0")}`

    // load json.gzip file
    const url = base_url + ym_str + ".json.gz"
    console.info(`loading month ${ym_str}...`)
    try {
        return await load_gzip_json(url)
    } catch {
        return null
    }
}

async function load_gzip(url) {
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

async function load_gzip_json(url) {
    return JSON.parse(await load_gzip(url))
}
