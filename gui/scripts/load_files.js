const base_url = "/data/"
const months_file = base_url + "months.json"

export async function loadAll() {
    const months = await Promise.all(
        (await loadGzipJson(months_file)).months.map(async month => [month, await loadMonth(month)])
    );
    // TODO: merge everything into a single object
}

async function loadMonth(time) {
    // get year and month
    const ym_str = typeof time === "string"
        ? time
        : `${time.getFullYear()}_${String(time.getMonth() + 1).padStart(2, "0")}`;

    // load json.gzip file
    const url = base_url + "/" + ym_str + ".json.gz"
    console.info(`loading month ${ym_str}...`)
    try {
        return await loadGzipJson(url)
    } catch {
        return null
    }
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
    return JSON.parse(await loadGzip(url))
}
