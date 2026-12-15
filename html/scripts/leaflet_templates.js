import { LatLngBounds, Polyline, TileLayer } from '../vendor/leaflet/leaflet.js';
import { createMap } from './leaflet_utils.js';
import { loadMonth } from './utils_loader.js';

// paths = ["START-DATE", ...]
// this allows me to lazy load it, instead of needing to load all at once!
export async function renderActivities(mapDomId, paths_start_datetime) {
    // create map and specify the open street map as the tile provider
    const map = createMap(mapDomId)
    new TileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {}).addTo(map)
    const bounds = new LatLngBounds();

    // sort paths by date, to make proper use of loadMonth caching system!
    const sorted_path_starts = [...paths_start_datetime].sort((a, b) => new Date(a) - new Date(b));

    for (const path_start_datetime of sorted_path_starts) {
        // load entire month worth of data
        const month = await loadMonth(new Date(path_start_datetime))

        // find activity and session
        const activity = month.activity.find(item =>
            item.sessions.some(session =>
                new Date(session.time_range.start) - new Date(path_start_datetime) === 0
            )
        );
        if (!activity) {
            console.warn(`No activity found with a session starting at '${path_start_datetime}'! Skipping...`);
            continue;
        }
        const session = activity.sessions.find(session =>
            new Date(session.time_range.start) - new Date(path_start_datetime) === 0
        );

        // elaborating sessions data
        const startMs = new Date(session.time_range.start).getTime();
        const endMs = new Date(session.time_range.end).getTime();
        const points = Object.entries(activity.points)
            .filter(([ts, _]) => {
                const t = new Date(ts).getTime();
                return t >= startMs && t <= endMs;
            })
            .map(([, p]) => p)
            .filter(p => p.latitude != null && p.longitude != null)
            .map(p => [p.latitude, p.longitude]);

        // utility to color paths
        function colorForSport(sport) {
            const SPORT_COLORS = {
                walking: 'green',
                running: 'red',
                cycling: 'blue',
            };
            const DEFAULT_COLOR = 'gray';
            return SPORT_COLORS[sport] ?? DEFAULT_COLOR;
        }

        // rendering path
        new Polyline(points, { color: colorForSport(session.sport), weight: 3 }).addTo(map)
        bounds.extend(new LatLngBounds(points))
        map.fitBounds(bounds, { padding: [30, 30] });
    }

}
