export class LruCache {
    #map = new Map();
    #max;
    constructor(max = 10) { this.#max = max; }

    get(key) {
        if (!this.#map.has(key)) return undefined;
        const v = this.#map.get(key);
        this.#map.delete(key);
        this.#map.set(key, v);
        return v;
    }

    set(key, value) {
        if (this.#map.has(key)) this.#map.delete(key);
        this.#map.set(key, value);
        if (this.#map.size > this.#max) {
            this.#map.delete(this.#map.keys().next().value);
        }
    }

    has(key) { return this.#map.has(key); }
    delete(key) { return this.#map.delete(key); }
    clear() { this.#map.clear(); }

    stats() { return { size: this.#map.size, max: this.#max }; }
}
