import { LatLngBounds, Polyline, TileLayer } from '../vendor/leaflet/leaflet.js';
import { createMap } from './leaflet_utils.js';
import { loadMonth } from './utils_loader.js';
import { secondsToHourMinuteSecond } from './utils_time.js';

// paths = ["START-DATE", ...]
// this allows me to lazy load it, instead of needing to load all at once!
export async function renderActivities(mapDomId, paths_start_datetime) {
    // create map and specify the open street map as the tile provider
    const map = createMap(mapDomId)
    new TileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19 }).addTo(map)
    const bounds = new LatLngBounds();

    // sort paths by date, to make proper use of loadMonth caching system!
    const sorted_path_starts = [...paths_start_datetime].sort((a, b) => new Date(a) - new Date(b));

    const overlay = document.createElement('div');
    overlay.textContent = `Loading 0 / ${sorted_path_starts.length}`;
    Object.assign(overlay.style, {
        position: 'absolute',
        top: '10px',
        left: '50%',
        transform: 'translateX(-50%)',
        zIndex: '1000',
        padding: '4px 8px',
        background: 'rgba(0,0,0,0.6)',
        color: 'white',
        fontFamily: 'sans-serif',
        fontSize: '12px',
        borderRadius: '4px',
        pointerEvents: 'none',
    });
    document.getElementById(mapDomId).appendChild(overlay);

    let loaded = 0;
    let failed = 0;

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
            overlay.textContent = `Loading ${loaded} / ${sorted_path_starts.length}`;
            failed++;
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
        if (points.length === 0) {
            console.warn(`Activity starting at '${path_start_datetime}' has no coordinates to render! Skipping...`);
            failed++;
            continue
        }
        const pathBounds = new LatLngBounds(points)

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
        const outline = new Polyline(points, {
            color: '#000',
            weight: 0,        // invisible at rest
            opacity: 1,
        }).addTo(map);
        const line = new Polyline(points, { color: colorForSport(session.sport), weight: 3 })
            .bindTooltip(`
                            Start:     ${path_start_datetime}<br>
                            Sport:     ${session.sport}<br>
                            Duration:  ${secondsToHourMinuteSecond(session.total_time)}<br>
                            Distance:  ${(session.total_distance / 1000.0).toFixed(2)}km<br>
                            Avg speed: ${(session.avg_speed * 3.6).toFixed(2)}km/h
                         `,
                { sticky: true })
            .on('pointerover', () => {
                outline.setStyle({ weight: 8 }).bringToFront();
                line.setStyle({ weight: 5 }).bringToFront();
            })
            .on('pointerout', () => {
                outline.setStyle({ weight: 0 });
                line.setStyle({ weight: 3 });
            })
            .on('click', (event) => {
                if (event.originalEvent.ctrlKey) {
                    const old_value = sessionStorage.getItem("selected_start_times")
                    sessionStorage.setItem("selected_start_times", JSON.stringify([path_start_datetime]));
                    window.open("maps.html", "_blank");
                    sessionStorage.setItem("selected_start_times", old_value);
                }
                else {
                    map.fitBounds(pathBounds)
                }
            })
            .addTo(map)
        bounds.extend(pathBounds)
        map.fitBounds(bounds, { padding: [30, 30] });
        loaded++;
        overlay.textContent = failed ?
            `Loading ${loaded} / ${sorted_path_starts.length} (${failed} failed)` :
            `Loading ${loaded} / ${sorted_path_starts.length}`;
    }

    overlay.textContent = failed ?
        `Loading ${loaded} / ${sorted_path_starts.length} (${failed} failed)` :
        `Loading ${loaded} / ${sorted_path_starts.length}`;
    setTimeout(() => overlay.textContent = `${loaded} Activities`, 3000);

    // hacky hook for shortcuts!
    document.getElementById(mapDomId).actions = {
        "restore_bounds": () => map.fitBounds(bounds, { padding: [30, 30] })
    }
}
