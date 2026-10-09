async function load_maybe_compressed_file(url) {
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
    const result = isGzip
        ? stream.pipeThrough(new DecompressionStream('gzip'))
        : stream;
    return await new Response(result).text();
}

async function load_maybe_compressed_json_file(url) {
    return JSON.parse(await load_maybe_compressed_file(url))
}
