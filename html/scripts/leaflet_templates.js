import { LatLngBounds, Polyline, TileLayer } from '../vendor/leaflet/leaflet.js';
import { createMap } from './leaflet_utils.js';

// paths = ["START-DATE", ...]
// this allows me to lazy load it, instead of needing to load all at once!
export async function renderPaths(mapDomId, paths) {


    // THIS IS JUST EXPERIMENTAL!!!
    const map = createMap(mapDomId)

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

    const points2 = [[45.040, 9.040], [45.042, 9.045], [45.044, 9.050], [45.046, 9.054], [45.048, 9.057], [45.050, 9.058], [45.052, 9.056],
    [45.054, 9.052], [45.056, 9.047], [45.058, 9.042], [45.060, 9.038], [45.062, 9.035], [45.064, 9.034], [45.066, 9.036],
    [45.068, 9.040], [45.070, 9.044], [45.072, 9.048], [45.074, 9.051], [45.076, 9.053], [45.078, 9.054]];
    new Polyline(points2, {
        color: 'red',
        weight: 3,
        opacity: 1,
    }).addTo(map);

    // fit map
    const bounds = new LatLngBounds(points);
    bounds.extend(new LatLngBounds(points2));
    map.fitBounds(bounds, { padding: [30, 30] });
    /// DELETE AFTER START IMPLEMENTING PROPER VERSION!!!

}
