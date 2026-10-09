export async function load_gzip(url) {
    // request file url
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`Failed to load ${url}: ${response.status}`);
    }

    // check if gzip compressed
    const buffer = await response.arrayBuffer();
    const bytes = new Uint8Array(buffer);
    const isGzip = bytes.length >= 2 &&
        bytes[0] === 0x1f &&
        bytes[1] === 0x8b;
    const stream = new Blob([buffer]).stream();

    // decompress if necessary and load 
    let result
    if (isGzip) {
        console.info(`Loading gzip compressed url: ${url}`)
        result = stream.pipeThrough(new DecompressionStream('gzip'))
    } else {
        console.info(`Loading url: ${url}`)
        result = stream
    }
    return await new Response(result).text();
}

export async function load_gzip_json(url) {
    return JSON.parse(await load_gzip(url))
}
