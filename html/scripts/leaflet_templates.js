import { LatLngBounds, Polyline, Icon, Marker, LatLng, LayerGroup, CircleMarker } from '../vendor/leaflet/leaflet.js';
import { connectAll, createGraph, resizeAll } from './echarts_utils.js';
import { createMap } from './leaflet_utils.js';
import { bottomCalcMax, bottomCalcMin, dateFilter, dateSorter, durationBottomCalcSum, durationFilter, numericFilter, regexFilter, uniqueBottomCalc } from './tabulator_templates.js';
import { createTable } from "./tabulator_utils.js"
import { loadMonth } from './utils_loader.js';
import { dateToHourMinuteSecond, dateToYearMonthDay, secondsToHourMinuteSecond } from './utils_time.js';

const COLOR_GRADIENT = [
    [0, [0, 0, 255]],
    [0.25, [0, 128, 128]],
    [0.5, [0, 255, 0]],
    [0.75, [255, 255, 0]],
    [1, [255, 0, 0]]
];
const COLORED_PATH_WEIGHT = 4

const THEME = {
    panel_bg: '#252A33',
    control_bg: '#343B47',
    control_border: '#505B6B',
    border: '#414A58',
    panel_border: 'rgba(220, 230, 245, 0.16)',
    btn_border: 'rgba(220, 230, 245, 0.20)',
    text: '#F1F5F9',
    text_muted: '#B0BBCB',
    text_faint: '#8995A6',
    error: '#FF6B6B',
};

// paths = ["START-DATE", ...]
// this allows me to lazy load it, instead of needing to load all at once!

export async function renderActivities(mapDomId, paths_start_datetime) {
    if (paths_start_datetime.length === 0) { window.close() }

    // create map and specify the open street map as the tile provider
    const map = createMap(mapDomId)
    const mapEl = document.getElementById(mapDomId);
    const wrap = document.createElement('div');
    Object.assign(wrap.style, {
        position: 'absolute',
        bottom: '8px',
        right: '8px',
        zIndex: '1000',
    });
    const toggle_btn = document.createElement('div');
    toggle_btn.textContent = '☰';
    Object.assign(toggle_btn.style, {
        width: '44px',
        height: '44px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: THEME.control_bg,
        border: `2px solid ${THEME.btn_border}`,
        borderRadius: '5px',
        boxSizing: 'border-box',
        cursor: 'pointer',
        fontSize: '21px',
        color: THEME.text,
        userSelect: 'none',
    });
    wrap.appendChild(toggle_btn);
    mapEl.appendChild(wrap);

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

    const activities_info = [];
    const shown_layers = new Set();

    // calculate bounds using selected activities only
    const getSelectedBounds = () => {
        const b = new LatLngBounds();
        for (const info of shown_layers) b.extend(info.bounds);
        return b;
    };

    for (const path_start_datetime of sorted_path_starts) {
        // load entire month worth of data
        const month = await loadMonth(new Date(path_start_datetime))
        if (!month) {
            console.warn(`Invalid activity start date '${path_start_datetime}'! Skipping...`);
            overlay.textContent = `Loading ${loaded} / ${sorted_path_starts.length}` + (failed ? ` (${failed} failed)` : "");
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
            overlay.textContent = `Loading ${loaded} / ${sorted_path_starts.length}` + (failed ? ` (${failed} failed)` : "");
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

        const has_points = points.length > 0;
        const pathBounds = has_points ? new LatLngBounds(points) : null;

        const info = {
            start: path_start_datetime,
            session,
            has_points,
            bounds: pathBounds,
            group: new LayerGroup(),
            outline: null,
            line: null,
            checkbox: null,
        };
        activities_info.push(info);

        if (!has_points) {
            console.warn(`Activity starting at '${path_start_datetime}' has no coordinates to render! Skipping...`);
            failed++;
            continue;
        }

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
        info.outline = new Polyline(points, {
            color: '#000',
            weight: 0,        // invisible at rest
            opacity: 1,
        });
        info.line = new Polyline(points, { color: colorForSport(session.sport), weight: 3 })
            .on('pointerover', () => {
                info.outline.setStyle({ weight: 8 }).bringToFront();
                info.line.setStyle({ weight: 5 }).bringToFront();
                overlay.style.whiteSpace = 'pre-wrap';
                overlay.textContent = `${session.extras.name}
Start: ${path_start_datetime}
Sport: ${session.sport}
Duration: ${secondsToHourMinuteSecond(session.total_time)}
Distance: ${(session.total_distance / 1000.0).toFixed(2)}km
Avg speed: ${(session.avg_speed * 3.6).toFixed(2)}km/h`;
            })
            .on('pointerout', () => {
                info.outline.setStyle({ weight: 0 });
                info.line.setStyle({ weight: 3 });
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
                    if (shown_layers.size) fitBoundsRespectingPanels(map, getSelectedBounds());
                }
            })
            .on('contextmenu', (event) => {
                event.originalEvent.preventDefault();
                if (shown_layers.has(info)) {
                    map.removeLayer(info.group);
                    shown_layers.delete(info);
                    info.checkbox.checked = false;
                }
            });
        info.outline.addTo(info.group);
        info.line.addTo(info.group);
        info.group.addTo(map);
        shown_layers.add(info);
        fitBoundsRespectingPanels(map, getSelectedBounds());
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

    mapEl.actions = {
        "restore_bounds": () => {
            if (shown_layers.size) fitBoundsRespectingPanels(map, getSelectedBounds());
        },
        "toggle_activity": (start, on) => {
            const info = activities_info.find(a => a.start === start);
            if (!info || !info.has_points) return;
            if (on && !shown_layers.has(info)) { info.group.addTo(map); shown_layers.add(info); }
            if (!on && shown_layers.has(info)) { map.removeLayer(info.group); shown_layers.delete(info); }
        },
    };

    // bottom-right activities panel
    const panel = document.createElement('div');
    Object.assign(panel.style, {
        position: 'absolute',
        bottom: '0',
        right: '0',
        background: THEME.panel_bg,
        color: THEME.text,
        font: '12px/1.5 system-ui, sans-serif',
        borderRadius: '6px',
        border: `2px solid ${THEME.panel_border}`,
        boxSizing: 'border-box',
        padding: '8px 10px',
        maxHeight: '60vh',
        overflowY: 'auto',
        display: 'none',
        whiteSpace: 'nowrap',
    });
    panel.addEventListener('wheel', (e) => e.stopPropagation(), { passive: true });
    panel.addEventListener('mousedown', (e) => e.stopPropagation());
    panel.addEventListener('pointerdown', (e) => e.stopPropagation());
    wrap.appendChild(panel);
    wrap.appendChild(toggle_btn);
    wrap.addEventListener('mouseenter', () => { panel.style.display = 'block'; toggle_btn.style.display = 'none'; });
    wrap.addEventListener('mouseleave', () => { panel.style.display = 'none'; toggle_btn.style.display = 'flex'; });
    mapEl.appendChild(wrap);

    activities_info.sort((a, b) => new Date(b.session.time_range.start) - new Date(a.session.time_range.start));
    for (const info of activities_info) {
        const row = document.createElement('div');
        Object.assign(row.style, {
            display: 'flex', alignItems: 'center', gap: '6px', padding: '3px 0',
            opacity: info.has_points ? '1' : '0.4',
        });
        const cb = document.createElement('input');
        cb.type = 'checkbox';
        cb.checked = info.has_points && shown_layers.has(info);
        cb.disabled = !info.has_points;
        info.checkbox = cb;
        cb.addEventListener('change', () => {
            mapEl.actions.toggle_activity(info.start, cb.checked);
        });
        const label = document.createElement('label');
        cb.id = `activity-${info.start}`;
        label.htmlFor = cb.id;
        const d = new Date(info.session.time_range.start);
        const hh = String(d.getHours()).padStart(2, '0');
        const mm = String(d.getMinutes()).padStart(2, '0');
        const ss = String(d.getSeconds()).padStart(2, '0');
        const dd = String(d.getDate()).padStart(2, '0');
        const mo = String(d.getMonth() + 1).padStart(2, '0');
        label.textContent = `${hh}:${mm}:${ss} ${dd}/${mo}/${d.getFullYear()} — ${info.session.extras.name}`;
        row.appendChild(cb);
        row.appendChild(label);
        const open = document.createElement('a');
        open.textContent = '↗';
        Object.assign(open.style, { color: '#8ab4f8', cursor: 'pointer', textDecoration: 'none', marginLeft: '4px' });
        open.href = '#';
        open.addEventListener('click', (e) => {
            e.preventDefault();
            const old_value = sessionStorage.getItem("selected_start_times");
            sessionStorage.setItem("selected_start_times", JSON.stringify([info.start]));
            window.open("maps.html", "_blank");
            sessionStorage.setItem("selected_start_times", old_value);
        });
        row.appendChild(open);
        panel.appendChild(row);
        row.addEventListener('mouseenter', () => {
            if (!info.has_points) return;
            row.style.color = THEME.text_faint
        });
        row.addEventListener('mouseleave', () => {
            if (!info.has_points) return;
            row.style.color = THEME.text
        });
        label.addEventListener('mouseenter', () => {
            if (!info.has_points) return;
            // fitBoundsRespectingPanels(map, info.bounds);
            info.outline.setStyle({ weight: 8 }).bringToFront();
            info.line.setStyle({ weight: 5 }).bringToFront();
        });
        label.addEventListener('mouseleave', () => {
            if (!info.has_points) return;
            info.outline.setStyle({ weight: 0 });
            info.line.setStyle({ weight: 3 });
        });
    }
}

function percentile(values, p) {
    if (!values.length) return 0;
    const sorted = [...values].sort((a, b) => a - b);
    const i = (sorted.length - 1) * p;
    const lo = Math.floor(i), hi = Math.ceil(i);
    return sorted[lo] + (sorted[hi] - sorted[lo]) * (i - lo);
}
function coloredPolyline(points, field, opts = {}, normFn = null, min = null, max = null) {
    const group = new LayerGroup();
    const ATAN_SIGMOID = (p = 5, center = 0.5) => t => {
        const a = Math.atan(-center * p);
        const b = Math.atan((1 - center) * p);
        return (Math.atan((t - center) * p) - a) / (b - a);
    };
    const values = points.filter(p => Number.isFinite(p[field])).map(point => point[field]);
    if (values.length === 0) {
        const llpoints = points.map(p => [p.latitude, p.longitude]);
        new Polyline(llpoints, { color: '#ccc', weight: 3, ...opts }).addTo(group);
        return group;
    }
    if (field === 'steepness') {
        min = percentile(values, 0.05);
        max = percentile(values, 0.95);
    } else {
        min = min !== null ? min : Math.min(...values);
        max = max !== null ? max : Math.max(...values);
    }
    const avg = values.reduce((mean, value, i) => mean + (value - mean) / (i + 1), 0);
    const center = max === min ? 0.5 : (avg - min) / (max - min);
    normFn = normFn !== null ? normFn : ATAN_SIGMOID(5, center);
    const getColor = value => {
        if (!Number.isFinite(value)) return '#ccc';
        const t = max === min ? 0.5 : Math.max(0, Math.min(1, normFn((value - min) / (max - min))));
        let i = 0;
        while (i < COLOR_GRADIENT.length - 2 && t > COLOR_GRADIENT[i + 1][0]) i++;
        const [t1, c1] = COLOR_GRADIENT[i];
        const [t2, c2] = COLOR_GRADIENT[i + 1];
        const ratio = (t - t1) / (t2 - t1);
        const rgb = c1.map((c, j) => Math.round(c + (c2[j] - c) * ratio));
        return `rgb(${rgb.join(', ')})`;
    };
    for (let i = 0; i < points.length - 1; i++) {
        const previous = points[i];
        const current = points[i + 1];
        new Polyline(
            [[previous.latitude, previous.longitude], [current.latitude, current.longitude]],
            { color: getColor(previous[field]), weight: 3, ...opts }
        ).addTo(group);
    }
    return group;
}

function fitBoundsRespectingPanels(map, bounds, extraPadding = [30, 30]) {
    const panels = map._panels ?? [];
    const panelWidth = panels.reduce((sum, p) => sum + (p.isOpen() ? parseFloat(p._width) : 0), 0);
    map.fitBounds(bounds, {
        paddingTopLeft: [extraPadding[0], extraPadding[1]],
        paddingBottomRight: [extraPadding[0] + panelWidth, extraPadding[1]],
    });
}

class OptionsPanel {
    constructor(map, { icon = '⚙', width = '340px' } = {}) {
        this.map = map;
        this.icon = icon;
        this._width = width;
        this.groups = [];
        this._build();
    }
    _build() {
        const mapEl = this.map.getContainer();
        (this.map._panels ??= []).push(this);
        this._btn = document.createElement('div');
        this._btn.innerHTML = this.icon;
        Object.assign(this._btn.style, {
            position: 'absolute',
            top: '8px',
            right: '8px',
            zIndex: '1000',
            width: '44px',
            height: '44px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: THEME.control_bg,
            border: `2px solid ${THEME.btn_border}`,
            borderRadius: '5px',
            boxSizing: 'border-box',
            cursor: 'pointer',
            userSelect: 'none',
            fontSize: '21px',
            color: THEME.text,
        });
        this._btn.addEventListener('click', (e) => { e.stopPropagation(); this.open(); });
        mapEl.appendChild(this._btn);
        this._panel = document.createElement('div');
        Object.assign(this._panel.style, {
            position: 'absolute',
            top: '0',
            right: '0',
            bottom: '0',
            width: this._width,
            zIndex: '1001',
            display: 'none',
            background: THEME.panel_bg,
            borderLeft: `2px solid ${THEME.panel_border}`,
            boxSizing: 'border-box',
            padding: '10px 12px',
            overflowY: 'auto',
            font: '13px/1.4 system-ui, sans-serif',
            color: THEME.text,
        });
        this._panel.addEventListener('click', (e) => e.stopPropagation());
        this._panel.addEventListener('wheel', (e) => e.stopPropagation(), { passive: true });
        this._panel.addEventListener('mousedown', (e) => e.stopPropagation());
        this._panel.addEventListener('dblclick', (e) => e.stopPropagation());
        this._panel.addEventListener('pointerdown', (e) => e.stopPropagation());
        this._panel.addEventListener('focusin', (e) => {
            if (e.target.matches('input, select, button, textarea')) this.map.dragging.disable();
        });
        this._panel.addEventListener('focusout', (e) => {
            if (e.target.matches('input, select, button, textarea')) this.map.dragging.enable();
        });
        mapEl.appendChild(this._panel);
        const close = document.createElement('div');
        close.textContent = '✕';
        Object.assign(close.style, {
            position: 'absolute',
            top: '8px',
            right: '10px',
            cursor: 'pointer',
            fontSize: '16px',
            color: THEME.text_muted,
            lineHeight: '1',
            zIndex: '1',
        });
        close.addEventListener('click', (e) => { e.stopPropagation(); this.close(); });
        this._panel.appendChild(close);
        this._groups = document.createElement('div');
        Object.assign(this._groups.style, { marginTop: '4px' });
        this._panel.appendChild(this._groups);
        this._escHandler = (e) => { if (e.key === 'Escape') this.close(); };
        document.addEventListener('keydown', this._escHandler);
        for (const group of this.groups) this._makeGroup(group.title, group.html, group.columns);
    }
    open() { this._btn.style.display = 'none'; this._panel.style.display = 'block'; }
    close() { this._btn.style.display = 'flex'; this._panel.style.display = 'none'; }
    isOpen() { return this._panel.style.display === 'block'; }
    toggle() { if (this._panel.style.display === 'block') this.close(); else this.open(); }
    addGroup(group) {
        this.groups.push(group);
        if (this._groups) this._makeGroup(group.title, group.html, group.columns);
        return this;
    }
    _makeGroup(title, html, columns = 1) {
        const g = document.createElement('div');
        const h = document.createElement('h4');
        h.textContent = title;
        h.style.textAlign = 'center';
        const isFirst = this._groups.childElementCount === 0;
        Object.assign(h.style, {
            margin: isFirst ? '0 0 10px' : '20px 0 10px',
            fontSize: '12px',
            textTransform: 'uppercase',
            letterSpacing: '.06em',
            color: THEME.text_muted,
            borderBottom: `1px solid ${THEME.border}`,
            paddingBottom: '3px',
        });
        g.appendChild(h);
        const cols = document.createElement('div');
        Object.assign(cols.style, {
            display: columns === 2 ? 'grid' : 'block',
            gridTemplateColumns: columns === 2 ? '1fr 1fr' : undefined,
            columnGap: columns === 2 ? '20px' : undefined,
        });
        cols.insertAdjacentHTML('beforeend', html);
        g.appendChild(cols);
        for (const label of g.querySelectorAll('label')) {
            Object.assign(label.style, {
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '1px 0',
                cursor: 'pointer',
                userSelect: 'none',
            });
        }
        this._groups.appendChild(g);
    }
}

export async function renderActivity(mapDomId, path_start_datetime) {
    // rearrange dom item (pure insanity, yoloing it :-)
    const root = document.getElementById(mapDomId);
    root.removeAttribute("id");
    const div1 = document.createElement("div");
    const div2 = document.createElement("div");
    const div3 = document.createElement("div");
    root.appendChild(div1);
    root.appendChild(div2);
    root.appendChild(div3);
    div2.id = mapDomId;
    root.style.display = "flex";
    root.style.flexDirection = "column";
    root.style.alignItems = "center";
    div1.style.height = "90px";
    div1.style.width = "100%";
    div2.style.height = "70vh";
    div2.style.width = "calc(100% - 100px)";
    div2.style.border = "1px solid #82B7F5"
    div2.style.borderRadius = "10px";
    div3.style.height = "1vh";
    div3.style.width = "100%";
    div1.style.display = "none";
    div2.style.display = "none";
    div3.style.display = "none";

    const loader = document.createElement('div');
    loader.textContent = 'Loading...';
    Object.assign(loader.style, {
        position: 'fixed',
        top: '50%',
        left: '50%',
        transform: 'translate(-50%, -50%)',
        zIndex: '999999',
        color: THEME.text_faint,
        font: '30px system-ui, sans-serif',
        pointerEvents: 'none',
    });
    document.body.appendChild(loader);

    const orig_layout = {
        d1: div1.style.height,
        d2h: div2.style.height,
        d2w: div2.style.width,
        d3: div3.style.height,
        d2b: div2.style.border,
        d2br: div2.style.borderRadius,
    };

    const map = createMap(mapDomId, {}, false)

    let maximized = false;
    const max_btn = document.createElement('div');
    max_btn.id = `${mapDomId}-max-btn`;
    max_btn.textContent = '⛶';
    Object.assign(max_btn.style, {
        position: 'absolute',
        bottom: '8px',
        right: '8px',
        zIndex: '1000',
        width: '44px',
        height: '44px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: THEME.control_bg,
        border: `2px solid ${THEME.btn_border}`,
        borderRadius: '5px',
        boxSizing: 'border-box',
        cursor: 'pointer',
        userSelect: 'none',
        fontSize: '21px',
        color: THEME.text,
    });
    max_btn.addEventListener('click', (e) => {
        e.stopPropagation();
        maximized = !maximized;
        if (maximized) {
            div1.style.height = '0';
            div1.style.display = "none";
            div2.style.height = '100vh';
            div2.style.width = '100vw';
            div2.style.border = "0px";
            div2.style.borderRadius = "0px";
            div3.style.height = '0';
            div3.style.display = "none";
            max_btn.textContent = '✕';
            document.documentElement.style.overflow = 'hidden';
            document.body.style.overflow = 'hidden';
        } else {
            div1.style.display = "flex";
            div1.style.height = orig_layout.d1;
            div2.style.height = orig_layout.d2h;
            div2.style.width = orig_layout.d2w;
            div2.style.border = orig_layout.d2b;
            div2.style.borderRadius = orig_layout.d2br;
            div3.style.display = "";
            div3.style.height = orig_layout.d3;
            max_btn.textContent = '⛶';
            document.documentElement.style.overflow = '';
            document.body.style.overflow = '';
        }
    });
    map.getContainer().appendChild(max_btn);

    const options = new OptionsPanel(map);

    const month = await loadMonth(new Date(path_start_datetime))
    if (!month) { window.close() }
    const activity = month.activity.find(item =>
        item.sessions.some(session =>
            new Date(session.time_range.start) - new Date(path_start_datetime) === 0
        )
    );
    if (!activity) { window.close() }

    // value correction
    const fmt_1 = v => Math.round(v * 10) / 10;
    function format_legend_value(field_name, position, value, fmt = "both") {
        if (field_name === 'movement_type') {
            return ['Idle', 'Walk', 'Run'][position];
        }
        const units = {
            speed: { unit: 'km/h', mul: 3.6 },
            distance: { unit: 'km', mul: 0.001 },
            altitude: { unit: 'm', mul: 1 },
            steepness: { unit: '%', mul: 1 },
            heart_rate: { unit: 'bpm', mul: 1 },
            cadence: { unit: 'rpm', mul: 1 },
            power: { unit: 'W', mul: 1 },
            temperature: { unit: '°C', mul: 1 },
            stance_time: { unit: 'ms', mul: 1 },
            step_length: { unit: 'm', mul: 1 },
            vertical_oscillation: { unit: 'cm', mul: 1 },
            vertical_ratio: { unit: '%', mul: 1 },
        };
        const u = units[field_name];
        const n = fmt_1(value * (u?.mul ?? 1));
        if (fmt === 'value') return `${n}`;
        if (fmt === 'unit') return u ? u.unit : '';
        return u ? `${n} ${u.unit}` : `${n}`;
    }


    // title / description
    const _d = new Date(activity.sessions[0].time_range.start);
    const _date = _d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
    const _time_str = _d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
    Object.assign(div1.style, {
        display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
        color: THEME.text, font: '13px/1.4 system-ui, sans-serif', boxSizing: 'border-box',
    });
    div1.innerHTML = `
        <div style="font-size:22px; font-weight:600;">${activity.extras.name || 'Activity'}</div>
        <div style="font-size:12px; color:${THEME.text_muted}; margin-top:2px;">${_date}<span style="margin-left:9px;">(${_time_str})</span></div>
    `;

    // compute on activity
    const data = Object.entries(activity.points).map(([timestamp, fields]) => ({ ...fields, timestamp: new Date(timestamp).getTime() }));
    let acc = 0;
    let split_idx = 0;
    const split_kind = { idle: 0, walk: 1, run: 2 };
    const splits = (activity.splits ?? []).map(s => ({
        start: new Date(s.time_range.start).getTime(),
        end: new Date(s.time_range.end).getTime(),
        id: split_kind[s.kind] ?? null,
    }));
    for (const point of data) {
        if (Number.isFinite(point.distance)) acc += point.distance;
        point.distance = acc;
        while (split_idx < splits.length && point.timestamp > splits[split_idx].end) split_idx++;
        const s = splits[split_idx];
        point.movement_type = (s && point.timestamp >= s.start && point.timestamp <= s.end) ? s.id : null;
    }
    const filtered_data = data.filter(point => Number.isFinite(point.latitude) && Number.isFinite(point.longitude))

    // Calculate steepness using nearby altitude samples.
    // Larger adaptive windows prevent sparse altitude recordings
    // from producing huge amounts of missing data.

    const STEEPNESS_WINDOWS = [100, 200, 400]; // meters (total window width)

    const altitude_points = data.filter(p =>
        Number.isFinite(p.altitude) &&
        Number.isFinite(p.distance)
    );

    // Binary search: first altitude sample whose distance >= target.
    function lowerBoundDistance(points, target) {
        let lo = 0;
        let hi = points.length;

        while (lo < hi) {
            const mid = (lo + hi) >> 1;
            if (points[mid].distance < target) lo = mid + 1;
            else hi = mid;
        }

        return lo;
    }

    for (const cur of filtered_data) {
        cur.steepness = null;

        for (const window of STEEPNESS_WINDOWS) {
            const half = window / 2;
            const minDistance = cur.distance - half;
            const maxDistance = cur.distance + half;

            const start = lowerBoundDistance(altitude_points, minDistance);

            let n = 0;
            let sx = 0, sy = 0, sxx = 0, sxy = 0;
            let minD = Infinity, maxD = -Infinity;

            for (let j = start; j < altitude_points.length; j++) {
                const p = altitude_points[j];

                if (p.distance > maxDistance) break;

                const dx = p.distance - cur.distance;

                n++;
                sx += dx;
                sy += p.altitude;
                sxx += dx * dx;
                sxy += dx * p.altitude;

                minD = Math.min(minD, p.distance);
                maxD = Math.max(maxD, p.distance);
            }

            const denominator = n * sxx - sx * sx;

            // Accept a sufficiently populated local regression.
            if (n >= 3 && maxD - minD >= 20 && denominator > 0) {
                const slope = (n * sxy - sx * sy) / denominator;

                cur.steepness = Math.round(slope * 10000) / 100;
                break;
            }
        }
    }

    const time_fields = [...new Set(data.flatMap(point => Object.entries(point).filter(([_, value]) => Number.isFinite(value) && value).map(([key]) => key)))]
        .filter(i => !(new Set(["latitude", "longitude", "timestamp", "distance"]).has(i)))
        .sort()
    const distance_fields = [...new Set(filtered_data.flatMap(point => Object.entries(point).filter(([_, value]) => Number.isFinite(value) && value).map(([key]) => key)))]
        .filter(i => !(new Set(["latitude", "longitude", "timestamp", "distance"]).has(i)))
        .sort()
    // Ensure steepness is available in both chart modes.
    if (!time_fields.includes('steepness')) {
        time_fields.push('steepness');
        // Copy calculated GPS steepness values back to the original data points.
        const steepnessByTimestamp = new Map(
            filtered_data.map(p => [p.timestamp, p.steepness])
        );

        for (const p of data) {
            if (steepnessByTimestamp.has(p.timestamp)) {
                p.steepness = steepnessByTimestamp.get(p.timestamp);
            }
        }
    }
    if (!distance_fields.includes('steepness')) {
        distance_fields.push('steepness');
    }
    loader.remove()

    const chart_sync_dot = new CircleMarker([0, 0], {
        radius: 5, color: '#000', fillColor: '#000', fillOpacity: 1, weight: 0,
    }).addTo(map);
    chart_sync_dot.setStyle({ opacity: 0, fillOpacity: 0 });
    const hide_sync_dot = () => chart_sync_dot.setStyle({ opacity: 0, fillOpacity: 0 });

    // ── charts section (div3) ─────────────────────────────────────────────
    const charts_root = document.createElement('div');
    Object.assign(charts_root.style, {
        width: 'calc(100% - 100px)',
        margin: '20px auto 0 auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '14px',
        font: '13px/1.4 system-ui, sans-serif',
        color: THEME.text,
        position: 'relative',
    });
    div3.appendChild(charts_root);

    if (!distance_fields.length && !time_fields.length) {
        div3.style.display = 'block';
        return;
    }

    let chart_mode = distance_fields.length ? 'distance' : 'time';
    const selected_fields = new Set([...time_fields, ...distance_fields]);
    let chart_refs = [];

    const charts_bar = document.createElement('div');
    Object.assign(charts_bar.style, {
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '10px',
        position: 'relative',
    });
    charts_root.appendChild(charts_bar);

    const fields_btn = document.createElement('div');
    fields_btn.textContent = 'Fields ▾';
    Object.assign(fields_btn.style, {
        background: THEME.control_bg,
        border: `2px solid ${THEME.btn_border}`,
        borderRadius: '5px',
        padding: '4px 10px',
        cursor: 'pointer',
        userSelect: 'none',
    });
    charts_bar.appendChild(fields_btn);

    const fields_menu = document.createElement('div');
    Object.assign(fields_menu.style, {
        display: 'none',
        position: 'absolute',
        top: '100%',
        left: '0',
        marginTop: '4px',
        zIndex: '2000',
        flexDirection: 'column',
        gap: '2px',
        background: THEME.panel_bg,
        border: `2px solid ${THEME.panel_border}`,
        borderRadius: '6px',
        padding: '8px 10px',
        maxHeight: '40vh',
        overflowY: 'auto',
        whiteSpace: 'nowrap',
        boxShadow: '0 4px 12px rgba(0,0,0,0.5)',
    });
    charts_bar.appendChild(fields_menu);
    fields_menu.addEventListener('wheel', (e) => e.stopPropagation(), { passive: true });
    fields_menu.addEventListener('click', (e) => e.stopPropagation());

    for (const f of [...new Set([...time_fields, ...distance_fields])]) {
        const row = document.createElement('label');
        Object.assign(row.style, {
            display: 'flex', alignItems: 'center', gap: '6px',
            cursor: 'pointer', userSelect: 'none', padding: '2px 0',
        });
        const cb = document.createElement('input');
        cb.type = 'checkbox';
        cb.checked = selected_fields.has(f);
        cb.addEventListener('change', () => {
            if (cb.checked) selected_fields.add(f); else selected_fields.delete(f);
            cb.blur();
            render_charts();
        });
        row.appendChild(cb);
        row.appendChild(document.createTextNode(f.replace(/_/g, ' ')));
        fields_menu.appendChild(row);
    }
    fields_btn.addEventListener('click', (e) => {
        e.stopPropagation();
        fields_menu.style.display = fields_menu.style.display === 'none' ? 'flex' : 'none';
    });
    document.addEventListener('click', () => { fields_menu.style.display = 'none'; });


    const mode_switch = document.createElement('div');
    Object.assign(mode_switch.style, { display: 'flex', gap: '4px' });
    const mk_mode_btn = (label, mode) => {
        const b = document.createElement('div');
        b.textContent = label;
        const has = mode === 'distance' ? distance_fields.length : time_fields.length;
        Object.assign(b.style, {
            background: THEME.control_bg,
            border: `2px solid ${THEME.btn_border}`,
            borderRadius: '5px',
            padding: '4px 10px',
            cursor: has ? 'pointer' : 'default',
            userSelect: 'none',
            opacity: has ? '1' : '0.4',
            pointerEvents: has ? 'auto' : 'none',
            color: chart_mode === mode ? THEME.text : THEME.text_muted,
            fontWeight: chart_mode === mode ? '600' : '400',
        });
        b.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            if (chart_mode === mode) return;
            chart_mode = mode;
            render_mode_buttons();
            b.blur();
            render_charts();
        });
        return b;
    };
    const render_mode_buttons = () => {
        mode_switch.innerHTML = '';
        mode_switch.appendChild(mk_mode_btn('Distance', 'distance'));
        mode_switch.appendChild(mk_mode_btn('Time', 'time'));
    };
    render_mode_buttons();
    charts_bar.appendChild(mode_switch);

    const charts_toggle = document.createElement('div');
    charts_toggle.textContent = '▾';
    Object.assign(charts_toggle.style, {
        background: THEME.control_bg,
        border: `2px solid ${THEME.btn_border}`,
        borderRadius: '5px',
        padding: '4px 10px',
        cursor: 'pointer',
        userSelect: 'none',
        color: THEME.text,
    });
    charts_toggle.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        const hidden = charts_container.style.display === 'none';
        charts_container.style.display = hidden ? '' : 'none';
        charts_toggle.textContent = hidden ? '▾' : '▸';
        if (hidden) scheduleChartResize();
    });
    charts_bar.appendChild(charts_toggle);

    const charts_container = document.createElement('div');
    Object.assign(charts_container.style, {
        display: 'grid',
        gridTemplateColumns: 'repeat(2, minmax(0, 1fr))',
        width: '100%',
        minWidth: '0',
        gap: '14px',
    });
    charts_root.appendChild(charts_container);

    function render_charts() {
        const scrollY = window.scrollY;
        for (const c of chart_refs) { try { c.dispose(); } catch { } }
        chart_refs = [];
        charts_container.innerHTML = '';

        const active_fields = chart_mode === 'distance' ? distance_fields : time_fields;
        const active_source = chart_mode === 'distance' ? filtered_data : data;
        const active_selected = [...selected_fields].filter(f => active_fields.includes(f));
        const t0 = chart_mode === 'time' ? (active_source[0]?.timestamp ?? 0) : 0;
        const span = chart_mode === 'time'
            ? ((active_source[active_source.length - 1]?.timestamp ?? 0) - t0) / 1000
            : 0;

        for (const field of active_selected) {
            const box = document.createElement('div');
            Object.assign(box.style, {
                height: '200px',
                background: THEME.panel_bg,
                minWidth: '0',
                maxWidth: '100%',
                border: `2px solid ${THEME.panel_border}`,
                borderRadius: '6px',
                boxSizing: 'border-box',
            });
            charts_container.appendChild(box);

            const chart = createGraph(box);
            chart.group = 'charts';
            chart_refs.push(chart);

            const unit = format_legend_value(field, 0, 0, 'unit');
            const points = active_source
                .filter(p => Number.isFinite(p[field]))
                .map(p => [
                    chart_mode === 'distance' ? (p.distance ?? 0) : (p.timestamp - t0) / 1000,
                    field === 'movement_type' ? p[field] : parseFloat(format_legend_value(field, 0, p[field], 'value')),
                ]);

            let xAxisOpts;
            if (chart_mode === 'time') {
                const step = [60, 120, 300, 600, 900, 1800, 3600, 7200, 10800, 14400, 21600, 28800, 43200, 86400].find(s => span / s <= 8) ?? 86400;
                xAxisOpts = {
                    interval: step,
                    axisLabel: { formatter: v => secondsToHourMinuteSecond(v) },
                };
            } else {
                xAxisOpts = {
                    axisLabel: { formatter: v => (v / 1000).toFixed(1) + 'km' },
                };
            }

            chart.setOption({
                title: { text: `${field.replace(/_/g, ' ').replace(/^./, c => c.toUpperCase())}${field === 'movement_type' ? '' : (unit ? ` (${unit})` : '')}`, left: 'center', textStyle: { fontSize: 12 } },
                grid: { left: 50, right: 20, top: 40, bottom: 30 },
                tooltip: {
                    trigger: 'axis',
                    axisPointer: { type: 'line' },
                    formatter: (params) => {
                        const p = params[0];
                        const x_val = p.value[0];
                        let idx = 0, best = Infinity;
                        for (let i = 0; i < active_source.length; i++) {
                            const px = chart_mode === 'distance'
                                ? (active_source[i].distance ?? 0)
                                : (active_source[i].timestamp - t0) / 1000;
                            const d = Math.abs(px - x_val);
                            if (d < best) { best = d; idx = i; }
                        }
                        const pt = active_source[idx];
                        if (pt) {
                            chart_sync_dot.setLatLng([pt.latitude, pt.longitude]);
                            chart_sync_dot.setStyle({ opacity: 1, fillOpacity: 1 });
                            chart_sync_dot.bringToFront();
                        }
                        const x = chart_mode === 'time'
                            ? secondsToHourMinuteSecond(x_val)
                            : (x_val / 1000).toFixed(1) + 'km';
                        const y = p.value[1] == null ? '—' : (field === 'movement_type' ? (['Idle', 'Walk', 'Run'][p.value[1]] ?? '—') : `${fmt_1(p.value[1])}${unit ? ' ' + unit : ''}`);
                        return `${x}<br/>${y}`;
                    },
                },
                xAxis: {
                    type: 'value',
                    scale: true,
                    boundaryGap: false,
                    min: chart_mode === 'time' ? 0 : 'dataMin',
                    max: chart_mode === 'time' ? span : 'dataMax',
                    name: chart_mode === 'distance' ? 'm' : 's',
                    ...xAxisOpts,
                },
                yAxis: field === 'movement_type' ? {
                    type: 'value',
                    min: 0,
                    max: 2,
                    interval: 1,
                    axisLabel: { formatter: v => ['Idle', 'Walk', 'Run'][v] ?? '' },
                } : {
                    type: 'value',
                    scale: true,
                    axisLabel: { formatter: v => fmt_1(v) },
                },
                series: [{
                    type: 'line',
                    showSymbol: false,
                    data: points,
                    lineStyle: { color: '#82B7F5' },
                }],
            });
        }

        for (const chart of chart_refs) {
            chart.getZr().on('globalout', () => hide_sync_dot());
        }

        if (chart_refs.length) connectAll('charts');

        requestAnimationFrame(() => {
            resizeAll();
            window.scrollTo(0, scrollY);
        });
    }
    render_charts();

    // Resize charts on viewport, zoom, and layout changes
    let resizeRAF = 0;
    const scheduleChartResize = () => {
        cancelAnimationFrame(resizeRAF);
        resizeRAF = requestAnimationFrame(() => {
            resizeAll();
        });
    };

    window.addEventListener('resize', scheduleChartResize, { passive: true });
    window.addEventListener('orientationchange', scheduleChartResize, { passive: true });
    window.visualViewport?.addEventListener('resize', scheduleChartResize, { passive: true });

    // Detect changes in chart/container dimensions, including layout changes
    const chartResizeObserver = new ResizeObserver(scheduleChartResize);
    chartResizeObserver.observe(charts_root);
    chartResizeObserver.observe(charts_container);

    // ── table section (div3) ──────────────────────────────────────────────
    const table_root = document.createElement('div');
    Object.assign(table_root.style, {
        width: 'calc(100% - 100px)',
        margin: '30px auto 0 auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '14px',
        font: '13px/1.4 system-ui, sans-serif',
        color: THEME.text,
        position: 'relative',
    });
    div3.appendChild(table_root);

    const table_bar = document.createElement('div');
    Object.assign(table_bar.style, {
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '10px',
        position: 'relative',
    });
    table_root.appendChild(table_bar);

    const table_mode_switch = document.createElement('div');
    Object.assign(table_mode_switch.style, { display: 'flex', gap: '4px' });
    const table_mode_buttons = {};
    const has_table_data = (mode) => {
        if (mode === 'pauses') return (activity.pauses ?? []).length > 0;
        if (mode === 'splits') return (activity.splits ?? []).length > 0;
        if (mode === 'laps') return (activity.laps ?? []).length > 0;
        if (mode === 'sessions') return (activity.sessions ?? []).length > 0;
        return false;
    };
    let table_mode = ['sessions', 'laps', 'pauses', 'splits'].find(m => has_table_data(m)) ?? 'sessions';
    const mk_table_mode_btn = (label, mode) => {
        const b = document.createElement('div');
        b.textContent = label;
        const has = has_table_data(mode);
        Object.assign(b.style, {
            background: THEME.control_bg,
            border: `2px solid ${THEME.btn_border}`,
            borderRadius: '5px',
            padding: '4px 10px',
            cursor: has ? 'pointer' : 'default',
            userSelect: 'none',
            opacity: has ? '1' : '0.4',
            pointerEvents: has ? 'auto' : 'none',
            color: table_mode === mode ? THEME.text : THEME.text_muted,
            fontWeight: table_mode === mode ? '600' : '400',
        });
        b.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            if (table_mode === mode) return;
            table_mode = mode;
            render_table_mode_buttons();
            b.blur();
            render_table();
            let scroll_tries = 0;
            const scroll_to_bar = () => {
                requestAnimationFrame(() => {
                    const y = table_bar.getBoundingClientRect().top + window.scrollY;
                    window.scrollTo({ top: y, behavior: 'smooth' });
                });
                if (++scroll_tries < 10) setTimeout(scroll_to_bar, 100);
            };
            scroll_to_bar();
        });
        return b;
    };
    const render_table_mode_buttons = () => {
        table_mode_switch.innerHTML = '';
        table_mode_buttons.sessions = mk_table_mode_btn('Sessions', 'sessions');
        table_mode_buttons.laps = mk_table_mode_btn('Laps', 'laps');
        table_mode_buttons.pauses = mk_table_mode_btn('Pauses', 'pauses');
        table_mode_buttons.splits = mk_table_mode_btn('Splits', 'splits');
        for (const k of ['sessions', 'laps', 'pauses', 'splits']) table_mode_switch.appendChild(table_mode_buttons[k]);
    };
    render_table_mode_buttons();
    table_bar.appendChild(table_mode_switch);

    const table_toggle = document.createElement('div');
    table_toggle.textContent = '▾';
    Object.assign(table_toggle.style, {
        background: THEME.control_bg,
        border: `2px solid ${THEME.btn_border}`,
        borderRadius: '5px',
        padding: '4px 10px',
        cursor: 'pointer',
        userSelect: 'none',
        color: THEME.text,
    });
    table_toggle.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        const hidden = table_container.style.display === 'none';
        table_container.style.display = hidden ? '' : 'none';
        table_toggle.textContent = hidden ? '▾' : '▸';
    });
    table_bar.appendChild(table_toggle);

    const table_container = document.createElement('div');
    Object.assign(table_container.style, {
        width: '100%',
    });
    table_root.appendChild(table_container);

    let current_table = null;
    function render_table() {
        if (current_table) { try { current_table.destroy(); } catch { } current_table = null; }
        table_container.innerHTML = '';

        let table_spec = null;

        if (table_mode === 'pauses') {
            const toDatetime = v => dateToYearMonthDay(v) + " " + dateToHourMinuteSecond(v);
            const data = (activity.pauses ?? []).map(p => {
                const s = new Date(p.time_range.start);
                const e = new Date(p.time_range.end);
                return {
                    start: toDatetime(s),
                    end: toDatetime(e),
                    duration: secondsToHourMinuteSecond(Math.round((e - s) / 1000)),
                };
            });
            table_spec = {
                layout: "fitColumns",
                initialSort: [{ column: "start", dir: "desc" }],
                columns: [
                    { title: "Start", field: "start", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMin },
                    { title: "End", field: "end", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMax },
                    { title: "Duration", field: "duration", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
                ],
                data,
            };
        }
        else if (table_mode === 'splits') {
            const toDatetime = v => dateToYearMonthDay(v) + " " + dateToHourMinuteSecond(v);
            const data = (activity.splits ?? []).map(s => {
                const a = new Date(s.time_range.start);
                const b = new Date(s.time_range.end);
                return {
                    kind: s.kind,
                    start: toDatetime(a),
                    end: toDatetime(b),
                    duration: secondsToHourMinuteSecond(Math.round((b - a) / 1000)),
                };
            });
            table_spec = {
                layout: "fitColumns",
                initialSort: [{ column: "start", dir: "asc" }],
                columns: [
                    { title: "Kind", field: "kind", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
                    { title: "Start", field: "start", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMin },
                    { title: "End", field: "end", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMax },
                    { title: "Duration", field: "duration", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
                ],
                data,
            };
        }
        else if (table_mode === 'sessions' || table_mode === 'laps') {
            const segs = (table_mode === 'sessions' ? activity.sessions : activity.laps) ?? [];
            const toDatetime = v => dateToYearMonthDay(v) + " " + dateToHourMinuteSecond(v);
            const toKmh = v => v == null ? null : Math.round(v * 3.6 * 100) / 100;
            // const is_set = v => v != null && v !== 0;
            const rows = segs.map((s, i) => {
                const a = new Date(s.time_range.start);
                const b = new Date(s.time_range.end);
                return {
                    idx: i + 1,
                    sport: s.sport,
                    start: toDatetime(a),
                    end: toDatetime(b),
                    total_time: s.total_time != null ? secondsToHourMinuteSecond(Math.round(s.total_time)) : null,
                    total_timer_time: s.total_timer_time != null ? secondsToHourMinuteSecond(Math.round(s.total_timer_time)) : null,
                    total_moving_time: s.total_moving_time != null ? secondsToHourMinuteSecond(Math.round(s.total_moving_time)) : null,
                    avg_speed: toKmh(s.avg_speed),
                    avg_timer_speed: toKmh(s.avg_timer_speed),
                    avg_moving_speed: toKmh(s.avg_moving_speed),
                    max_speed: toKmh(s.max_speed),
                    total_distance: s.total_distance != null ? Math.round(s.total_distance) / 1000 : null,
                    avg_cadence: s.avg_cadence != null ? Math.round(s.avg_cadence * 100) / 100 : null,
                    max_cadence: s.max_cadence != null ? Math.round(s.max_cadence * 100) / 100 : null,
                    avg_heart_rate: s.avg_heart_rate != null ? Math.round(s.avg_heart_rate * 100) / 100 : null,
                    max_heart_rate: s.max_heart_rate != null ? Math.round(s.max_heart_rate * 100) / 100 : null,
                    avg_power: s.avg_power != null ? Math.round(s.avg_power * 100) / 100 : null,
                    max_power: s.max_power != null ? Math.round(s.max_power * 100) / 100 : null,
                    normalized_power: s.normalized_power != null ? Math.round(s.normalized_power * 100) / 100 : null,
                    total_work: s.total_work != null ? Math.round(s.total_work * 100) / 100 : null,
                    avg_stance_time: s.avg_stance_time != null ? Math.round(s.avg_stance_time * 100) / 100 : null,
                    avg_step_length: s.avg_step_length != null ? Math.round(s.avg_step_length * 100) / 100 : null,
                    avg_temperature: s.avg_temperature != null ? Math.round(s.avg_temperature * 100) / 100 : null,
                    max_temperature: s.max_temperature != null ? Math.round(s.max_temperature * 100) / 100 : null,
                    min_temperature: s.min_temperature != null ? Math.round(s.min_temperature * 100) / 100 : null,
                    avg_vertical_oscillation: s.avg_vertical_oscillation != null ? Math.round(s.avg_vertical_oscillation * 100) / 100 : null,
                    avg_vertical_ratio: s.avg_vertical_ratio != null ? Math.round(s.avg_vertical_ratio * 100) / 100 : null,
                    min_altitude: s.min_altitude != null ? Math.round(s.min_altitude * 100) / 100 : null,
                    max_altitude: s.max_altitude != null ? Math.round(s.max_altitude * 100) / 100 : null,
                    total_ascent: s.total_ascent != null ? Math.round(s.total_ascent * 100) / 100 : null,
                    total_descent: s.total_descent != null ? Math.round(s.total_descent * 100) / 100 : null,
                    total_calories: s.total_calories != null ? Math.round(s.total_calories * 100) / 100 : null,
                    total_cycles: s.total_cycles != null ? Math.round(s.total_cycles * 100) / 100 : null,
                    total_anaerobic_training_effect: s.total_anaerobic_training_effect != null ? Math.round(s.total_anaerobic_training_effect * 100) / 100 : null,
                    total_aerobic_training_effect: s.total_aerobic_training_effect != null ? Math.round(s.total_aerobic_training_effect * 100) / 100 : null,
                };
            });
            const all_cols = [
                { title: "#", field: "idx", sorter: "number" },
                { title: "Sport", field: "sport", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
                { title: "Start", field: "start", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMin },
                { title: "End", field: "end", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMax },
                { title: "Time", field: "total_time", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
                { title: "Timer time", field: "total_timer_time", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
                { title: "Moving time", field: "total_moving_time", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
                { title: "Distance", field: "total_distance", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Avg speed", field: "avg_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Avg timer speed", field: "avg_timer_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Avg moving speed", field: "avg_moving_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Max speed", field: "max_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Avg cadence", field: "avg_cadence", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Max cadence", field: "max_cadence", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Avg HR", field: "avg_heart_rate", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Max HR", field: "max_heart_rate", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Avg power", field: "avg_power", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Max power", field: "max_power", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Norm power", field: "normalized_power", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Total work", field: "total_work", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Avg stance time", field: "avg_stance_time", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Avg step length", field: "avg_step_length", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Avg temperature", field: "avg_temperature", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Max temperature", field: "max_temperature", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Min temperature", field: "min_temperature", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "min" },
                { title: "Avg vert osc", field: "avg_vertical_oscillation", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Avg vert ratio", field: "avg_vertical_ratio", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Min altitude", field: "min_altitude", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "min" },
                { title: "Max altitude", field: "max_altitude", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Ascent", field: "total_ascent", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Descent", field: "total_descent", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Calories", field: "total_calories", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Cycles", field: "total_cycles", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Anaerobic TE", field: "total_anaerobic_training_effect", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
                { title: "Aerobic TE", field: "total_aerobic_training_effect", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            ];
            const columns = all_cols.filter(c =>
                c.field === 'idx' || c.field === 'start' || c.field === 'end' ||
                (c.field === 'sport' && table_mode === 'sessions') ||
                rows.some(r => r[c.field] != null && r[c.field] !== 0)
            );
            table_spec = {
                layout: "fitDataTable",
                initialSort: [{ column: "idx", dir: "asc" }],
                columns,
                data: rows,
            };
        }

        if (!table_spec || !table_spec.data || table_spec.data.length === 0) {
            return
        }

        Object.assign(table_container.style, {
            color: '',
            font: '',
            textAlign: '',
            padding: '',
        });
        current_table = createTable(table_container, table_spec);
    }
    render_table();

    // build chart
    div1.style.display = "flex";
    div2.style.display = "block";
    div3.style.display = "block";
    if (filtered_data.length === 0) {
        div2.style.display = "none"
        return
    }
    const fields = [...new Set(filtered_data.flatMap(point => Object.entries(point).filter(([_, value]) => Number.isFinite(value)).map(([key]) => key)))];
    fields.sort()
    fields.unshift("none")
    const pathBounds = new LatLngBounds(filtered_data.map(p => [p.latitude, p.longitude]))
    fitBoundsRespectingPanels(map, pathBounds)

    let auto_fit = true;
    let range = null;
    let active_data = filtered_data;
    let curr_field = "";
    let fields_lines = {};
    let current_colored = null;

    function update_legend(field) {
        const el = document.getElementById(`${mapDomId}-legend`)
        if (!el) return
        const stops = COLOR_GRADIENT.map(([t, rgb]) => `rgb(${rgb.join(',')}) ${t * 100}%`).join(', ')
        const strip = `<div style="border-radius:3px; border:1px solid ${THEME.btn_border}; overflow:hidden;"><div style="height:10px; background:linear-gradient(to right, ${stops});"></div></div>`
        if (field === 'none') {
            el.innerHTML = `${strip}<div style="display:flex; justify-content:space-between; margin-top:2px; font-size:11px; color:${THEME.text_muted};"><span>--</span><span>--</span><span>--</span></div>`
            return
        }
        const values = active_data.filter(p => Number.isFinite(p[field])).map(p => p[field])
        if (values.length === 0) {
            el.innerHTML = `${strip}<div style="display:flex; justify-content:space-between; margin-top:2px; font-size:11px; color:${THEME.text_muted};"><span>--</span><span>--</span><span>--</span></div>`
            return
        }
        let min, max, avg;
        if (field === 'steepness') {
            min = percentile(values, 0.05);
            max = percentile(values, 0.95);
            avg = values.reduce((m, v, i) => m + (v - m) / (i + 1), 0);
        } else {
            min = Math.min(...values);
            max = Math.max(...values);
            avg = values.reduce((m, v, i) => m + (v - m) / (i + 1), 0);
        }
        el.innerHTML = `${strip}<div style="display:flex; justify-content:space-between; margin-top:2px; font-size:11px; color:${THEME.text_muted};"><span>${format_legend_value(field, 0, min)}</span><span>${format_legend_value(field, 1, avg)}</span><span>${format_legend_value(field, 2, max)}</span></div>`
    }
    function color_by(field) {
        if (field === curr_field && current_colored) return
        if (current_colored) { map.removeLayer(current_colored); current_colored = null; }
        let cached = fields_lines[field];
        if (!cached) {
            let nf = null, mn = null, mx = null;
            if (field === "movement_type") { nf = t => t; mn = 0; mx = 2; }
            else if (field === "steepness") {
                const vals = active_data
                    .filter(p => Number.isFinite(p.steepness))
                    .map(p => p.steepness);
                mn = percentile(vals, 0.05);
                mx = percentile(vals, 0.95);
                nf = t => t;
            }
            cached = coloredPolyline(active_data, field, { weight: COLORED_PATH_WEIGHT }, nf, mn, mx);
            fields_lines[field] = cached;
        }
        cached.addTo(map);
        current_colored = cached;
        curr_field = field;
        update_legend(field);
        rebuild_minmax(field);
    }

    // start/end markers
    function pinIcon(color, inner) {
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="25" height="41" viewBox="0 0 25 41">
        <path d="M12.5 0C5.6 0 0 5.6 0 12.5C0 21.9 12.5 41 12.5 41S25 21.9 25 12.5C25 5.6 19.4 0 12.5 0Z" fill="${color}" stroke="#000" stroke-opacity="0.3" stroke-width="1"/>
        ${inner}
    </svg>`;
        return new Icon({
            iconUrl: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg),
            iconSize: [25, 41],
            iconAnchor: [12, 41],
            popupAnchor: [1, -34],
        });
    }
    const markers_group = new LayerGroup()

    // session markers
    function sessionIcon(number) {
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10.5" fill="#fff" stroke="#000" stroke-width="2" />
        <circle cx="12" cy="12" r="7" fill="none" stroke="#000" stroke-width="2" />
        <text x="12" y="12"
            text-anchor="middle"
            dominant-baseline="central"
            fill="#000"
            font-size="9"
            font-weight="bold"
            font-family="Arial, sans-serif">${number}</text>
    </svg>`;
        return new Icon({
            iconUrl: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg),
            iconSize: [24, 24],
            iconAnchor: [12, 12],
        });
    }
    const sessions_group = new LayerGroup()
    const session_anchors = activity.sessions.slice(0, -1).map((session, index) => {
        const fp = filtered_data.find(e => e.timestamp >= new Date(session.time_range.end)) || filtered_data.at(-1)
        return { lat: fp.latitude, lng: fp.longitude, ts: fp.timestamp, icon: sessionIcon(index + 1) }
    })

    // laps markers
    function lapIcon(number) {
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10.5" fill="#fff" stroke="#000" stroke-width="1.5" />
        <text x="12" y="12"
            text-anchor="middle"
            dominant-baseline="central"
            fill="#000"
            font-size="12"
            font-weight="bold"
            font-family="Arial, sans-serif">${number}</text>
    </svg>`;
        return new Icon({
            iconUrl: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg),
            iconSize: [24, 24],
            iconAnchor: [12, 12],
        });
    }
    const laps_group = new LayerGroup()
    const lap_anchors = activity.laps.slice(0, -1).map((lap, index) => {
        const fp = filtered_data.find(e => e.timestamp >= new Date(lap.time_range.end)) || filtered_data.at(-1)
        return { lat: fp.latitude, lng: fp.longitude, ts: fp.timestamp, icon: lapIcon(index + 1) }
    })

    // pause markers
    function pauseIcon() {
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="25" height="41" viewBox="0 0 25 41">
        <path d="M12.5 0C5.6 0 0 5.6 0 12.5C0 21.9 12.5 41 12.5 41S25 21.9 25 12.5C25 5.6 19.4 0 12.5 0Z" fill="#f39c12" stroke="#000" stroke-opacity="0.3" stroke-width="1"/>
        <rect x="9" y="7" width="2.5" height="10" fill="#fff"/>
        <rect x="13.5" y="7" width="2.5" height="10" fill="#fff"/>
    </svg>`;
        return new Icon({
            iconUrl: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg),
            iconSize: [25, 41],
            iconAnchor: [12, 41],
            popupAnchor: [1, -34],
        });
    }
    const pauses_group = new LayerGroup()
    const pause_anchors = activity.pauses.map(pause => {
        const fp = filtered_data.find(e => e.timestamp >= new Date(pause.time_range.start)) || filtered_data.at(-1)
        return { lat: fp.latitude, lng: fp.longitude, ts: fp.timestamp, icon: pauseIcon() }
    })

    // stopped markers
    function stopIcon() {
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="25" height="41" viewBox="0 0 25 41">
        <path d="M12.5 0C5.6 0 0 5.6 0 12.5C0 21.9 12.5 41 12.5 41S25 21.9 25 12.5C25 5.6 19.4 0 12.5 0Z" fill="#8e44ad" stroke="#000" stroke-opacity="0.3" stroke-width="1"/>
        <rect x="9" y="7" width="7" height="10" fill="#fff"/>
    </svg>`;
        return new Icon({
            iconUrl: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg),
            iconSize: [25, 41],
            iconAnchor: [12, 41],
            popupAnchor: [1, -34],
        });
    }
    const stopped_group = new LayerGroup()
    const STOP_REARM_DISTANCE = 25;  // meters
    function compute_stops(points) {
        const stops = []
        let was_stopped = false;
        let last_stop_distance = -Infinity;
        for (const point of points) {
            if (point.speed === 0) {
                if (!was_stopped && (point.distance - last_stop_distance) > STOP_REARM_DISTANCE) {
                    stops.push(point);
                    was_stopped = true;
                    last_stop_distance = point.distance;
                }
            } else if (Number.isFinite(point.speed)) {
                was_stopped = false;
            }
        }
        return stops
    }
    const any_stopped_point = compute_stops(filtered_data).length > 0

    // minmax markers
    const minmax_group = new LayerGroup()
    function minmaxIcon(label, color) {
        const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="25" height="41" viewBox="0 0 25 41">
        <path d="M12.5 0C5.6 0 0 5.6 0 12.5C0 21.9 12.5 41 12.5 41S25 21.9 25 12.5C25 5.6 19.4 0 12.5 0Z" fill="${color}" stroke="#000" stroke-opacity="0.3" stroke-width="1"/>
        <text x="12.5" y="16" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="bold" fill="#fff">${label}</text>
    </svg>`;
        return new Icon({
            iconUrl: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg),
            iconSize: [25, 41],
            iconAnchor: [12, 41],
            popupAnchor: [1, -34],
        });
    }
    function rebuild_minmax(field) {
        minmax_group.clearLayers();
        if (!field || field === 'none') return;
        let minPoint = null, maxPoint = null, minV = Infinity, maxV = -Infinity;
        for (const p of active_data) {
            const v = p[field];
            if (!Number.isFinite(v)) continue;
            if (v < minV) { minV = v; minPoint = p; }
            if (v > maxV) { maxV = v; maxPoint = p; }
        }
        if (minPoint) new Marker(new LatLng(minPoint.latitude, minPoint.longitude), { icon: minmaxIcon('▼', '#3498db') }).addTo(minmax_group);
        if (maxPoint) new Marker(new LatLng(maxPoint.latitude, maxPoint.longitude), { icon: minmaxIcon('▲', '#e74c3c') }).addTo(minmax_group);
    }

    // rebuild functions
    let outline_layer = null;
    function rebuild_markers() {
        // start/end
        markers_group.clearLayers();
        const a = active_data[0], b = active_data[active_data.length - 1];
        new Marker(new LatLng(a.latitude, a.longitude), { icon: pinIcon('#2ecc40', `<polygon points="10,8 10,17 17,12.5" fill="#fff"/>`) }).addTo(markers_group);
        new Marker(new LatLng(b.latitude, b.longitude), { icon: pinIcon('#e74c3c', `<rect x="9" y="8" width="7" height="9" fill="#fff"/>`) }).addTo(markers_group);
        // sessions/laps/pauses — anchors within slice time span
        const t0 = active_data[0].timestamp, t1 = active_data[active_data.length - 1].timestamp;
        sessions_group.clearLayers();
        for (const m of session_anchors) if (m.ts >= t0 && m.ts <= t1) new Marker(new LatLng(m.lat, m.lng), { icon: m.icon }).addTo(sessions_group);
        laps_group.clearLayers();
        for (const m of lap_anchors) if (m.ts >= t0 && m.ts <= t1) new Marker(new LatLng(m.lat, m.lng), { icon: m.icon }).addTo(laps_group);
        pauses_group.clearLayers();
        for (const m of pause_anchors) if (m.ts >= t0 && m.ts <= t1) new Marker(new LatLng(m.lat, m.lng), { icon: m.icon }).addTo(pauses_group);
        // stops — recomputed from the slice
        stopped_group.clearLayers();
        for (const point of compute_stops(active_data)) {
            new Marker(new LatLng(point.latitude, point.longitude), { icon: stopIcon() }).addTo(stopped_group);
        }
    }
    function rebuild_view() {
        active_data = range ? filtered_data.slice(range.start, range.end + 1) : filtered_data;
        if (active_data.length === 0) active_data = filtered_data;
        const active_points = active_data.map(p => [p.latitude, p.longitude]);
        if (outline_layer) map.removeLayer(outline_layer);
        outline_layer = new Polyline(active_points, { color: '#000', weight: COLORED_PATH_WEIGHT * 2, opacity: 1 }).addTo(map);
        rebuild_markers();
        if (current_colored) { map.removeLayer(current_colored); current_colored = null; }
        fields_lines = {};
        const prev_field = curr_field;
        curr_field = "";
        if (prev_field) color_by(prev_field);
        else { update_legend(prev_field || "none"); rebuild_minmax(prev_field || "none"); }
        update_range_stats();
        if (auto_fit) fitBoundsRespectingPanels(map, new LatLngBounds(active_points));
    }

    // setup markers
    const marker_types = {
        start_end: markers_group,
        laps: laps_group,
        pauses: pauses_group,
        sessions: sessions_group,
        stops: stopped_group,
        minmax: minmax_group,
    };
    const marker_state = {
        start_end: true,
        laps: false,
        pauses: false,
        stops: false,
        sessions: false,
        minmax: false,
    };

    const baseLayers = map._baseLayers || {};

    // range resolvers
    function resolve_range(mode, fromStr, toStr) {
        const N = filtered_data.length;
        const parse = (s, name) => {
            if (s == null || String(s).trim() === "") return null;
            const n = Number(s);
            if (!Number.isFinite(n)) throw new Error(`${name} must be a number`);
            return n;
        };
        const from = parse(fromStr, "from");
        const to = parse(toStr, "to");
        if (from !== null && to !== null && from > to) throw new Error("from must be ≤ to");
        const first_ge = (pred) => { let lo = 0, hi = N; while (lo < hi) { const m = (lo + hi) >> 1; if (pred(filtered_data[m])) hi = m; else lo = m + 1; } return lo; };
        let startIdx, endIdx;
        if (mode === "index") {
            startIdx = from === null ? 0 : Math.max(0, Math.min(N - 1, Math.round(from)));
            endIdx = to === null ? N - 1 : Math.max(0, Math.min(N - 1, Math.round(to)));
        } else if (mode === "distance") {
            startIdx = from === null ? 0 : first_ge(p => p.distance >= from * 1000);
            if (startIdx >= N) startIdx = N - 1;
            if (to === null) endIdx = N - 1;
            else { endIdx = first_ge(p => p.distance > to * 1000) - 1; if (endIdx < 0) endIdx = 0; }
        } else if (mode === "time") {
            const t0 = filtered_data[0].timestamp;
            startIdx = from === null ? 0 : first_ge(p => p.timestamp - t0 >= from * 60000);
            if (startIdx >= N) startIdx = N - 1;
            if (to === null) endIdx = N - 1;
            else { endIdx = first_ge(p => p.timestamp - t0 > to * 60000) - 1; if (endIdx < 0) endIdx = 0; }
        } else if (mode === "laps" || mode === "sessions") {
            const arr = mode === "laps" ? activity.laps : activity.sessions;
            const name = mode === "laps" ? "lap" : "session";
            const lo = from === null ? 1 : Math.round(from);
            const hi = to === null ? arr.length : Math.round(to);
            if (lo < 1 || lo > arr.length) throw new Error(`no such ${name}: ${lo}`);
            if (hi < 1 || hi > arr.length) throw new Error(`no such ${name}: ${hi}`);
            const startTs = new Date(arr[lo - 1].time_range.start).getTime();
            const endTs = new Date(arr[hi - 1].time_range.end).getTime();
            startIdx = lo === 1 ? 0 : first_ge(p => p.timestamp >= startTs) + 1;
            if (startIdx >= N) startIdx = N - 1;
            if (startIdx < 0) startIdx = 0;
            endIdx = first_ge(p => p.timestamp > endTs);
            if (endIdx >= N) endIdx = N - 1;
            if (endIdx < 0) endIdx = 0;
        } else throw new Error(`unknown mode: ${mode}`);
        if (startIdx > endIdx) throw new Error("empty range");
        return [startIdx, endIdx];
    }
    function has_range() {
        return !!range && (range.start !== 0 || range.end !== filtered_data.length - 1);
    }
    function update_range_stats() {
        const N = filtered_data.length;
        const a = range ? range.start : 0;
        const b = range ? range.end : N - 1;
        const set = (id, v) => { const el = document.getElementById(`${mapDomId}-${id}`); if (el) el.textContent = v; };
        set("range-stats-indices", `${a} - ${b}`);
        if (active_data.length < 2) {
            set("range-stats-distance", "--");
            set("range-stats-time", "--");
            set("range-stats-speed", "--");
        } else {
            const first = active_data[0], last = active_data[active_data.length - 1];
            const dist_km = (last.distance - first.distance) / 1000;
            const time_s = (last.timestamp - first.timestamp) / 1000;
            set("range-stats-distance", `${fmt_1(dist_km)} km`);
            set("range-stats-time", secondsToHourMinuteSecond(time_s));
            set("range-stats-speed", time_s > 0 ? `${fmt_1(dist_km / (time_s / 3600))} km/h` : "--");
        }
        const cancel = document.getElementById(`${mapDomId}-range-cancel`);
        if (cancel) {
            cancel.style.color = has_range() ? THEME.text : THEME.text_faint;
            cancel.style.cursor = has_range() ? 'pointer' : 'default';
        }
    }
    function set_range_error(msg) {
        const el = document.getElementById(`${mapDomId}-range-error`);
        if (!el) return;
        el.style.textAlign = "center";
        el.textContent = msg;
    }

    // hacky hook for shortcuts!
    document.getElementById(mapDomId).actions = {
        "restore_bounds": () => fitBoundsRespectingPanels(map, new LatLngBounds(active_data.map(p => [p.latitude, p.longitude])),
        ),
        "list_colorable_by": () => fields,
        "set_colored_by": (field) => { color_by(field) },
        "set_marker": (type, value) => {
            const group = marker_types[type];
            if (!group) return;
            const next = value === null ? !marker_state[type] : value;
            marker_state[type] = next;
            if (next) group.addTo(map);
            else map.removeLayer(group);
        },
        "set_base_map": (name) => {
            const layer = baseLayers[name];
            if (!layer) return;
            for (const [n, l] of Object.entries(baseLayers)) {
                if (n !== name) map.removeLayer(l);
            }
            if (!map.hasLayer(layer)) map.addLayer(layer);
        },
        "toggle_options": () => options.toggle(),
        "set_range": (mode, fromStr, toStr) => {
            try {
                const [a, b] = resolve_range(mode, fromStr, toStr);
                range = { start: a, end: b };
                set_range_error("");
                rebuild_view();
            } catch (err) {
                set_range_error(err.message);
            }
        },
        "clear_range": () => {
            if (!has_range()) return;
            range = null;
            set_range_error("");
            rebuild_view();
        },
        "set_range_autofit": (v) => { auto_fit = v; },
        "toggle_maximize": () => document.getElementById(`${mapDomId}-max-btn`).click(),
    }

    const baseNames = Object.keys(baseLayers);
    if (baseNames.length) {
        const current = baseNames.find(n => map.hasLayer(baseLayers[n]));
        options.addGroup({
            title: 'Base map',
            html: baseNames.map(n => `<label><input type="radio" name="baseMap" value="${n}"${n === current ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_base_map('${n}')"> ${n}</label>`).join(''),
            columns: 2
        });
    }
    function refresh_base_map_availability() {
        const z = map.getZoom();
        for (const [name, layer] of Object.entries(baseLayers)) {
            const maxZ = layer.options?.maxZoom ?? Infinity;
            const unavailable = z > maxZ;
            const input = document.querySelector(`input[name="baseMap"][value="${CSS.escape(name)}"]`);
            if (!input) continue;
            if (unavailable) {
                input.disabled = true;
                input.style.opacity = '0.4';
                input.style.pointerEvents = 'none';
            } else {
                input.disabled = false;
                input.style.opacity = '';
                input.style.pointerEvents = '';
            }
        }
    }
    map.on('zoomend', refresh_base_map_availability);
    refresh_base_map_availability();

    // setup control options
    const colorable_fields = fields.filter(f => !['latitude', 'longitude', 'timestamp'].includes(f));
    const default_field = colorable_fields.includes('speed') ? 'speed' : colorable_fields[0];
    const pretty = f => f.replace(/_/g, ' ').replace(/^./, c => c.toUpperCase());
    if (default_field) {
        const radio_group = {
            title: 'Path color',
            html: colorable_fields.map(f => `<label><input type="radio" name="colorBy" value="${f}"${f === default_field ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_colored_by('${f}')"> ${pretty(f)}</label>`).join('') + `<div id="${mapDomId}-legend" style="grid-column:1/-1; margin-top:6px;"></div>`,
            columns: 2
        };
        options.addGroup(radio_group);
    }

    let html = `<label><input type="checkbox"${marker_state.start_end ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_marker('start_end', this.checked)">Endpoints</label>`
    if (activity.sessions.length > 1) {
        html += `<label><input type="checkbox"${marker_state.sessions ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_marker('sessions', this.checked)">Sessions</label>`
    }
    if (activity.laps.length > 1) {
        html += `<label><input type="checkbox"${marker_state.laps ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_marker('laps', this.checked)">Laps</label>`
    }
    if (activity.pauses.length > 0) {
        html += `<label><input type="checkbox"${marker_state.pauses ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_marker('pauses', this.checked)">Pauses</label>`
    }
    if (any_stopped_point) {
        html += `<label><input type="checkbox"${marker_state.stops ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_marker('stops', this.checked)">Stops</label>`
    }
    html += `<label><input type="checkbox"${marker_state.minmax ? ' checked' : ''} onchange="document.getElementById('${mapDomId}').actions.set_marker('minmax', this.checked)">Extremes</label>`
    options.addGroup({ title: 'Show markers', html, columns: 2 });

    let range_options = `<option value="distance">Distance (km)</option>
        <option value="time">Time (min)</option>`
    if (activity.laps.length > 1) range_options += `<option value="laps">Laps (#)</option>`
    if (activity.sessions.length > 1) range_options += `<option value="sessions">Sessions (#)</option>`
    range_options += `<option value="index">Index (#)</option>`
    const inputStyle = `width:70px; font:inherit; padding:2px 4px; box-sizing:border-box; background:${THEME.control_bg}; color:${THEME.text}; border:1px solid ${THEME.control_border};`;
    const selectStyle = `flex:1; font:inherit; padding:2px 4px; box-sizing:border-box; background:${THEME.control_bg}; color:${THEME.text}; border:1px solid ${THEME.control_border};`;
    const buttonStyle = `flex:1; font:inherit; padding:3px 6px; cursor:pointer; background:${THEME.control_bg}; color:${THEME.text}; border:1px solid ${THEME.control_border};`;
    options.addGroup({
        title: 'Range',
        html: `
<div style="display:flex; gap:6px; align-items:center;">
<input id="${mapDomId}-range-from" type="text" placeholder="from" style="${inputStyle}"
    onkeydown="if (event.key === 'Enter') document.getElementById('${mapDomId}-range-confirm').click()">
    <select id="${mapDomId}-range-mode" style="${selectStyle}">
        ${range_options}
    </select>
<input id="${mapDomId}-range-to" type="text" placeholder="to" style="${inputStyle}"
    onkeydown="if (event.key === 'Enter') document.getElementById('${mapDomId}-range-confirm').click()">
</div>
<div style="display:flex; gap:6px; margin-top:6px;">
    <button id="${mapDomId}-range-confirm" type="button" style="${buttonStyle}" onclick="document.getElementById('${mapDomId}').actions.set_range(document.getElementById('${mapDomId}-range-mode').value, document.getElementById('${mapDomId}-range-from').value, document.getElementById('${mapDomId}-range-to').value)">Confirm</button>
    <button id="${mapDomId}-range-cancel" type="button" style="${buttonStyle}" onclick="document.getElementById('${mapDomId}').actions.clear_range()">Cancel</button>
</div>
<div style="margin-top:6px; font-size:11px; color:${THEME.text_muted};">
    <label style="display:flex; align-items:center; gap:6px; cursor:pointer; user-select:none;">
        <input id="${mapDomId}-range-autofit" type="checkbox" checked
            onchange="document.getElementById('${mapDomId}').actions.set_range_autofit(this.checked)"> Auto-fit on range change
    </label>
</div>
<div id="${mapDomId}-range-stats" style="margin-top:8px; font-size:11px; color:${THEME.text_muted};">
    <div style="display:flex; justify-content:space-between;">
        <span>Range</span><span id="${mapDomId}-range-stats-indices">-- - --</span>
    </div>
    <div style="display:flex; justify-content:space-between; margin-top:2px;">
        <span>Distance</span><span id="${mapDomId}-range-stats-distance">--</span>
    </div>
    <div style="display:flex; justify-content:space-between; margin-top:2px;">
        <span>Time</span><span id="${mapDomId}-range-stats-time">--</span>
    </div>
    <div style="display:flex; justify-content:space-between; margin-top:2px;">
        <span>Avg speed</span><span id="${mapDomId}-range-stats-speed">--</span>
    </div>
</div>
<div id="${mapDomId}-range-error"
     style="margin-top:4px;
            font-size:11px;
            color:${THEME.error};
            height:16px;
            line-height:16px;
            overflow:hidden;">
</div>
`
    });

    for (const [type, group] of Object.entries(marker_types)) {
        if (marker_state[type]) group.addTo(map);
    }
    rebuild_view();
    if (default_field) color_by(default_field);
}
