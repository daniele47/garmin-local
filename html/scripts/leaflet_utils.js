import { LeafletMap, Canvas } from '../vendor/leaflet/leaflet.js';

const maps = [];

export function createMap(dom, options = {}) {
    const map = new LeafletMap(dom, {
        attributionControl: false,
        renderer: new Canvas(),
        ...options
    });
    maps.push(map);
    return map;
}

export function destroyAllMaps() {
    while (maps.length) {
        const map = maps.pop();
        map.off();
        map.remove();
    }
}
