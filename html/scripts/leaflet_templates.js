import { LatLngBounds, Polyline, TileLayer } from '../vendor/leaflet/leaflet.js';
import { createMap } from './leaflet_utils.js';

// paths = ["START-DATE", ...]
// this allows me to lazy load it, instead of needing to load all at once!
export async function renderPaths(mapDom, paths) {


    // THIS IS JUST EXPERIMENTAL!!!
    const map = createMap('map')

    new TileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {}).addTo(map)

    // render point over map
    const points = [[45.000, 9.000], [45.001, 9.004], [45.002, 9.008], [45.003, 9.011], [45.004, 9.013], [45.005, 9.014], [45.006, 9.013],
    [45.007, 9.011], [45.008, 9.008], [45.009, 9.004], [45.010, 9.000], [45.011, 8.997], [45.012, 8.994], [45.013, 8.992], [45.014, 8.991],
    [45.015, 8.992], [45.016, 8.994], [45.017, 8.997], [45.018, 9.000], [45.019, 9.003]];
    new Polyline(points, {
        color: 'blue',
        weight: 3,
        opacity: 1,
    }).addTo(map);

    // fit map
    map.fitBounds(new LatLngBounds(points), {
        padding: [30, 30]
    });
    /// DELETE AFTER START IMPLEMENTING PROPER VERSION!!!

}
