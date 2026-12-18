import { LatLngBounds, Polyline, Marker, DivIcon } from '../vendor/leaflet/leaflet.js';
import { createMap } from './leaflet_utils.js';
import { loadMonth } from './utils_loader.js';

// paths = ["START-DATE", ...]
// this allows me to lazy load it, instead of needing to load all at once!
export async function renderActivities(mapDomId, paths_start_datetime) {
    if (paths_start_datetime.length === 0) { window.close() }

    // create map and specify the open street map as the tile provider
    const map = createMap(mapDomId)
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
        if (!month) {
            console.warn(`Invalid activity start date '${path_start_datetime}'! Skipping...`);
            overlay.textContent = `Loading ${loaded} / ${sorted_path_starts.length}` + failed ? ` (${failed} failed)` : "";
            failed++
            continue
        }

        // find activity and session
        const activity = month.activity.find(item =>
            item.sessions.some(session =>
                new Date(session.time_range.start) - new Date(path_start_datetime) === 0
            )
        );
        if (!activity) {
            console.warn(`No activity found with a session starting at '${path_start_datetime}'! Skipping...`);
            overlay.textContent = `Loading ${loaded} / ${sorted_path_starts.length}` + failed ? ` (${failed} failed)` : "";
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
                walking: '#FF2D55',  // Vivid pink
                running: '#FF9500',  // Bright orange
                cycling: '#00B8D9',  // Cyan
            };
            const DEFAULT_COLOR = '#B45AFF'; // Purple
            return SPORT_COLORS[sport] ?? DEFAULT_COLOR;
        }

        // rendering path
        const outline = new Polyline(points, {
            color: '#000',
            weight: 0,        // invisible at rest
            opacity: 1,
        }).addTo(map);
        const line = new Polyline(points, { color: colorForSport(session.sport), weight: 3 })
            .on('pointerover', () => {
                outline.setStyle({ weight: 8 }).bringToFront();
                line.setStyle({ weight: 5 }).bringToFront();
                overlay.style.whiteSpace = 'pre-wrap';
                overlay.textContent = `${session.extras.name}
Start: ${path_start_datetime}
Sport: ${session.sport}
Duration: ${secondsToHourMinuteSecond(session.total_time)}
Distance: ${(session.total_distance / 1000.0).toFixed(2)}km
Avg speed: ${(session.avg_speed * 3.6).toFixed(2)}km/h`;
            })
            .on('pointerout', () => {
                outline.setStyle({ weight: 0 });
                line.setStyle({ weight: 3 });
                overlay.textContent = `${loaded} Activities`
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

    if (loaded === 0) { window.close() }

    overlay.textContent = failed ? `Loading ${loaded} / ${sorted_path_starts.length} (${failed} failed)` : `Loading ${loaded} / ${sorted_path_starts.length}`;
    if (failed) {
        setTimeout(() => overlay.textContent = `${loaded} Activities`, 3000)
    } else {
        overlay.textContent = `${loaded} Activities`
    }

    // hacky hook for shortcuts!
    document.getElementById(mapDomId).actions = {
        "restore_bounds": () => map.fitBounds(bounds, { padding: [30, 30] })
    }
}

export async function renderActivity(mapDomId, path_start_datetime) {
    const map = createMap(mapDomId);

    const overlay = document.createElement('div');
    overlay.textContent = 'Loading activity...';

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

    const month = await loadMonth(new Date(path_start_datetime));

    if (!month) {
        window.close();
        return;
    }

    const activity = month.activity.find(item =>
        item.sessions.some(session =>
            new Date(session.time_range.start) - new Date(path_start_datetime) === 0
        )
    );

    if (!activity) {
        window.close();
        return;
    }

    const d = new Date(activity.sessions[0].time_range.start);

    overlay.innerHTML = `
        <div style="text-align: center;">
            ${activity.extras.name || "Generic activity"}<br>
            ${d.getDate()} ${d.toLocaleString('en-GB', { month: 'long' })} ${d.getFullYear()}
        </div>
    `;

    // Get GPS points, preserving their original order.
    const points = Object.values(activity.points).filter(point =>
        point.latitude != null && point.longitude != null
    );
    console.log(points)

    if (points.length < 2) {
        return;
    }

    // Calculate altitude range.
    const altitudes = points
        .map(point => point.altitude)
        .filter(altitude => Number.isFinite(altitude));

    const minAltitude = altitudes.length ? Math.min(...altitudes) : 0;
    const maxAltitude = altitudes.length ? Math.max(...altitudes) : 0;

    // Blue -> Green -> Yellow -> Red.
    const gradient = [
        [0, [0, 0, 255]],
        [1 / 3, [0, 255, 0]],
        [2 / 3, [255, 255, 0]],
        [1, [255, 0, 0]]
    ];

    const getAltitudeColor = altitude => {
        if (!Number.isFinite(altitude) || altitudes.length === 0) {
            return '#888888';
        }

        const t = maxAltitude === minAltitude
            ? 0
            : (altitude - minAltitude) / (maxAltitude - minAltitude);

        let i = 0;

        while (i < gradient.length - 2 && t > gradient[i + 1][0]) {
            i++;
        }

        const [t1, c1] = gradient[i];
        const [t2, c2] = gradient[i + 1];

        const ratio = (t - t1) / (t2 - t1);

        const rgb = c1.map((c, j) =>
            Math.round(c + (c2[j] - c) * ratio)
        );

        return `rgb(${rgb.join(',')})`;
    };

    const latLngs = points.map(point => [
        point.latitude,
        point.longitude
    ]);

    const pathBounds = new LatLngBounds(latLngs);

    // Black outline underneath the route.
    new Polyline(latLngs, {
        color: '#000',
        weight: 6,
        opacity: 1
    }).addTo(map);

    // Draw altitude-colored segments.
    points.slice(1).forEach((point, i) => {
        const previous = points[i];

        const altitude =
            Number.isFinite(previous.altitude) &&
                Number.isFinite(point.altitude)
                ? (previous.altitude + point.altitude) / 2
                : null;

        new Polyline([
            [previous.latitude, previous.longitude],
            [point.latitude, point.longitude]
        ], {
            color: getAltitudeColor(altitude),
            weight: 3
        }).addTo(map);
    });

    map.fitBounds(pathBounds, { padding: [30, 30] });

    // Shortcuts.
    document.getElementById(mapDomId).actions = {
        restore_bounds: () => map.fitBounds(pathBounds, { padding: [30, 30] })
    };
}
