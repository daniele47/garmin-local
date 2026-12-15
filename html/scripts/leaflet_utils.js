import { LeafletMap } from '../vendor/leaflet/leaflet.js';

const maps = [];

export function createMap(dom, options = {}) {
    const map = new LeafletMap(dom, {
        attributionControl: false,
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
