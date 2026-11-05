import { createGraph, resizeAll, destroyAllGraphs } from "/scripts/echarts_utils.js"
import { monthlyGraph, generateCustomAreaOpts } from "/scripts/echarts_templates.js"
import { mergeEntries, reduceByDay, reduceByWeek } from "/scripts/utils_data.js"
import { createTable, destroyAllTables } from "./scripts/tabulator_utils.js";

// customize categories
const ALLOWED_PARAMS = ["cat", "sub", "month"];
const CATEGORIES = {
    "health": ["heart-rate", "stress", "respiration", "spo2", "sleep", "hrv"],
    "movement": ["steps", "floors", "intensity-minutes", "calories", "altitude"],
    "tables": ["movement", "sleep", "hrv", "activity"]
}
const NAMES = {
    "health": "Health", "movement": "Movement", "heart-rate": "Heart rate", "hrv": "Heart rate variancy",
    "respiration": "Respiration rate", "steps": "Steps", "floors": "Floors", "spo2": "Oxygen Saturation",
    "intensity-minutes": "Intensity minutes", "calories": "Calories", "altitude": "Altitude", "stress": "Stress",
    "sleep": "Sleep", "tables": "Tables", "activity": "Activity",
};
const COLORS = {
    red: "red",
    orange: "#ff994d",
    yellow: "#b6d634",
    blue: "#5070dd",
    dark_blue: "#505372",
    green: "#22c55e",
}
const GRAPH_DIV = document.getElementById("graph")
const TABLE_DIV = document.getElementById("table")
let MAIN_GRAPH = null
let MAIN_TABLE = null

// utility methods
function renderGraphs(cat, sub) {
    if (cat === "health" || cat === "movement") {
        if (MAIN_GRAPH === null) {
            MAIN_GRAPH = createGraph(GRAPH_DIV)
        }
        destroyAllTables()
        MAIN_TABLE = null
    } else if (cat === "tables") {
        if (MAIN_TABLE === null) {
            MAIN_TABLE = createTable(TABLE_DIV)
        }
        destroyAllGraphs()
        MAIN_GRAPH = null
    }

    if (cat === "health") {
        if (sub === "heart-rate") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.heart_rate ?? {});
                const data2 = Object.entries(monthlyData?.monitoring?.current_day_resting_heart_rate ?? {});
                const data3 = Object.entries(monthlyData?.monitoring?.total_resting_heart_rate ?? {});
                return {
                    color: [COLORS.orange, COLORS.blue, COLORS.dark_blue],
                    series: [
                        {
                            id: "heart_rate", type: 'line', showSymbol: false, data: processData(data1), name: 'Heart rate',
                            markLine: { data: [{ type: 'max' }, { type: 'min' }, { type: "average" }] }
                        },
                        { type: 'line', showSymbol: false, data: processData(data2), name: 'Current day resting heart rate' },
                        { type: 'line', showSymbol: false, data: processData(data3), name: 'Total resting heart rate' },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} bpm`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} bpm" } },
                }
            })
        } else if (sub === "stress") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.stress_level ?? {});
                const data2 = Object.entries(monthlyData?.monitoring?.body_battery ?? {});
                return {
                    color: [COLORS.orange, COLORS.blue],
                    series: [
                        {
                            id: "stress", type: 'line', showSymbol: false, data: processData(data1), name: 'Stress rate', sampling: 'lttb',
                            markLine: { data: [{ type: "average" }, { type: "min" }, { type: "max" }] }
                        },
                        { type: 'line', showSymbol: false, data: processData(data2), name: 'Body battery' },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} %`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} %" } },
                }
            })
        } else if (sub === "respiration") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.respiration_rate ?? {});
                return {
                    color: [COLORS.blue],
                    series: [
                        {
                            id: "respiration", type: 'line', showSymbol: false, data: processData(data1), name: 'Respiration rate',
                            markLine: { data: [{ type: 'max' }, { type: 'min' }, { type: "average" }] }, sampling: 'lttb',
                        }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} br/min`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} br/min" } },
                }
            })
        } else if (sub === "spo2") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.oxygen_saturation ?? {});
                return {
                    color: [COLORS.blue],
                    series: [
                        { id: "spo2", type: 'line', showSymbol: false, data: processData(data1), name: 'Oxygen saturation', markLine: { data: [{ type: 'max' }, { type: 'min' }, { type: 'average' }] } }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} %`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} %" }, scale: true },
                }
            })
        } else if (sub === "sleep") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                let data1 = [];
                let data2 = [];
                const mapLevelStrToInt = { "awake": 1, "rem": 2, "light": 3, "deep": 4 }
                const mapLevelIntToStr = ["", "awake", "rem", "light", "deep"]
                for (const sleep of monthlyData?.sleep ?? []) {
                    for (const sleepLevel of sleep.levels) {
                        data1.push([sleepLevel.time_range.start, mapLevelStrToInt[sleepLevel.value]])
                    }
                    data1.push([sleep.levels.at(-1).time_range.end, 0])
                    data2.push([sleep.levels.at(0).time_range.start, sleep.stats.overall_sleep_score])
                    data2.push([sleep.levels.at(-1).time_range.end, sleep.stats.overall_sleep_score])
                }
                return {
                    color: [COLORS.dark_blue, COLORS.orange],
                    series: [
                        { ...generateCustomAreaOpts(clampDate, "toNext"), id: "sleep", data: processData(data1, null, { includeNeighbors: true }), name: 'Sleep level', label: { show: false }, yAxisIndex: 0, },
                        { id: "sleep_score", type: "line", showSymbol: false, data: processData(data2), name: "Sleep score", yAxisIndex: 1, markLine: { data: [{ type: 'max' }, { type: 'min' }, { type: 'average' }] } }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} %`, },
                    yAxis: [
                        { type: 'value', alignTicks: true, axisLabel: { formatter: v => mapLevelIntToStr[v] ?? "" }, scale: true, minInterval: 1, min: 0, max: 4 },
                        { type: 'value', alignTicks: true, axisLabel: { formatter: "{value} %" }, scale: true, min: 0, max: 100 },
                    ]
                }
            })
        } else if (sub === "hrv") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData) => {
                let data1 = [];
                let data2 = [];
                let data3 = [];
                let data4 = [];
                let data5 = [];
                let data6 = [];
                for (const hrv of monthlyData?.hrv ?? []) {
                    let values = Object.entries(hrv.values)
                    for (const [time, value] of values) {
                        data1.push([time, value])
                    }
                    let start = values.at(0)[0]
                    let end = values.at(-1)[0]
                    data2.push([start, hrv.stats.weekly_average])
                    data3.push([start, hrv.stats.baseline_balanced_lower])
                    data4.push([start, hrv.stats.baseline_balanced_upper - hrv.stats.baseline_balanced_lower])
                    data5.push([start, hrv.stats.baseline_low_upper])
                    data6.push([start, hrv.stats.baseline_balanced_upper])
                    if (start !== end) {
                        data2.push([end, hrv.stats.weekly_average])
                        data3.push([end, hrv.stats.baseline_balanced_lower])
                        data4.push([end, hrv.stats.baseline_balanced_upper - hrv.stats.baseline_balanced_lower])
                        data5.push([end, hrv.stats.baseline_low_upper])
                        data6.push([end, hrv.stats.baseline_balanced_upper])
                    }
                }
                data1 = processData(data1)
                data2 = processData(data2)
                data3 = processData(data3)
                data4 = processData(data4)
                data5 = processData(data5)
                data6 = processData(data6)
                return {
                    color: [COLORS.dark_blue, COLORS.blue, COLORS.green, COLORS.red],
                    series: [
                        { id: "hrv", type: "line", showSymbol: false, data: data1, name: "Heart rate variancy" },
                        { id: "hrv_weekly_avg", type: "line", showSymbol: false, data: data2, name: "Heart rate variancy weekly average" },
                        { id: "hrv_bal_lower", type: "line", stack: "bal", showSymbol: false, data: data3, name: "Hrv balanced", },
                        { id: "hrv_bal_upper_area", type: "line", stack: "bal", showSymbol: false, data: data4, name: "Hrv balanced", areaStyle: { opacity: 0.1 }, tooltip: { show: false } },
                        { id: "hrv_bal_upper", type: "line", showSymbol: false, data: data6, name: "Hrv balanced" },
                        { id: "hrv_low_upper", type: "line", showSymbol: false, data: data5, name: "Hrv low", areaStyle: { opacity: 0.1 } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} ms`, },
                    yAxis: [
                        { type: 'value', alignTicks: true, axisLabel: { formatter: "{value} ms" } },
                    ]
                }
            })
        }
    } else if (cat === "movement") {
        if (sub === "steps") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                const data1 = processData(Object.entries(monthlyData?.monitoring?.steps ?? {}), true);
                const data2 = reduceByDay(data1, Math.max)
                return {
                    color: [COLORS.blue, COLORS.dark_blue],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Steps' },
                        { ...generateCustomAreaOpts(clampDate), data: data2, name: 'Daily steps', markLine: { data: [{ type: 'average' }, { type: 'max' }] } }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} steps`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} steps" } },
                }
            })
        } else if (sub === "floors") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                const data1 = processData(Object.entries(monthlyData?.monitoring?.floors_up ?? {}), true);
                const data2 = processData(Object.entries(monthlyData?.monitoring?.floors_down ?? {}).map(([date, value]) => [date, value * -1]), true);
                const data3 = reduceByDay(data1, Math.max)
                const data4 = reduceByDay(data2, Math.min)
                const opts = generateCustomAreaOpts(clampDate);
                return {
                    color: [COLORS.blue, COLORS.yellow, COLORS.dark_blue, COLORS.orange],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Floors up' },
                        { type: 'line', showSymbol: false, data: data2, name: 'Floors down' },
                        { ...opts, data: data3, name: 'Daily floors up', markLine: { data: [{ type: 'average' }, { type: 'max' }] } },
                        { ...opts, label: { ...opts.label, position: "bottom", }, data: data4, name: 'Daily floors down', markLine: { data: [{ type: 'average' }, { type: 'min' }] } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} floors`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} floors" } },
                }
            })
        } else if (sub === "intensity-minutes") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                const tmp2 = Object.entries(monthlyData?.monitoring?.moderate_activity_minutes ?? {});
                const tmp3 = Object.entries(monthlyData?.monitoring?.vigorous_activity_minutes ?? {}).map(([date, value]) => [date, value * 2]);
                const tmpMerged = mergeEntries(tmp2, tmp3)
                const tmpDaily = reduceByDay(tmpMerged, (a, b) => a + b)
                const data1 = processData(tmpMerged, true)
                const data2 = processData(tmp2, true)
                const data3 = processData(tmp3, true)
                const data4 = processData(tmpDaily)
                const week_ms = 1000 * 60 * 60 * 24 * 7
                const data5 = processData(reduceByWeek(tmpDaily, (a, b) => a + b), false, { spanRight: week_ms - 1 })
                return {
                    color: [COLORS.blue, COLORS.yellow, COLORS.orange, COLORS.dark_blue],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Intensity minutes' },
                        { type: 'line', showSymbol: false, data: data2, name: 'Moderate intensity minutes' },
                        { type: 'line', showSymbol: false, data: data3, name: 'Vigorous intensity minutes' },
                        {
                            ...generateCustomAreaOpts(clampDate), data: data4, name: 'Daily intensity minutes',
                            markLine: { data: [{ type: 'max' }, { type: 'average' }] }
                        },
                        {
                            ...generateCustomAreaOpts(clampDate, week_ms), name: 'Weekly intensity minutes', data: data5, itemStyle: { opacity: 0.2 },
                            markLine: { data: [{ type: 'max' }, { type: 'average' }] }
                        },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} min`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} min" } },
                }
            })
        } else if (sub === "calories") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                const data1 = processData(Object.entries(monthlyData?.monitoring?.calories ?? {}), true)
                const data2 = reduceByDay(data1, Math.max)
                return {
                    color: [COLORS.yellow, COLORS.orange],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Calories' },
                        { ...generateCustomAreaOpts(clampDate), data: data2, name: 'Daily calories', markLine: { data: [{ type: 'average' }, { type: 'max' }] } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} Kcal`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} Kcal" } },
                }
            })
        } else if (sub === "altitude") {
            monthlyGraph(MAIN_GRAPH, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.altitude ?? {});
                return {
                    color: [COLORS.blue],
                    series: [
                        { type: 'line', showSymbol: false, data: processData(data1), name: 'Altitude', markLine: { data: [{ type: 'max' }, { type: 'min' }] }, areaStyle: { opacity: 0.1 } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} m`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} m" } },
                }
            })
        }
    }
}

function renderBars(cat, sub) {
    let [catBar, subBar] = document.querySelectorAll('.bar');

    // populate categories
    catBar.innerHTML = '<span class="label">Categories</span>';
    for (const c in CATEGORIES) {
        const a = document.createElement('a');
        a.className = 'item' + (c === cat ? ' active' : '');
        a.href = '?' + new URLSearchParams({ ...Object.fromEntries(new URLSearchParams(location.search)), cat: c, sub: '' });
        a.textContent = NAMES[c];
        catBar.appendChild(a);
    }

    // populate subcategories
    subBar.innerHTML = '<span class="label">Subcategories</span>';
    (CATEGORIES[cat] || []).forEach(s => {
        const a = document.createElement('a');
        a.className = 'item' + (s === sub ? ' active' : '');
        a.href = '?' + new URLSearchParams({ ...Object.fromEntries(new URLSearchParams(location.search)), cat, sub: s });
        a.textContent = NAMES[s];
        subBar.appendChild(a);
    });
}


function render() {
    const params = new URLSearchParams(location.search);

    let cat = params.get("cat");
    let sub = params.get("sub");
    render.cache ??= {}

    // restore cached subcategory if missing
    if (!cat || !Object.hasOwn(CATEGORIES, cat)) cat = render.cache.cat ?? Object.keys(CATEGORIES)[0]
    if (!sub || !CATEGORIES[cat].includes(sub)) sub = render.cache[cat] ?? CATEGORIES[cat][0];
    render.cache.cat = cat;
    render.cache[cat] = sub;

    // rebuild with only the allowed params
    const clean = new URLSearchParams();
    for (const key of ALLOWED_PARAMS) {
        const value = params.get(key);
        if (value != null) clean.set(key, value);
    }
    if (clean.toString() !== params.toString()) {
        history.replaceState(history.state, '', `?${clean}`);
    }

    // render category/subcategory
    renderBars(cat, sub)
    renderGraphs(cat, sub)

    // make body visible (avoids artifacts)
    document.body.style.visibility = "";
}

// avoid reloading page on button click
document.addEventListener('click', (e) => {
    const a = e.target.closest('a');
    if (!a) return;
    e.preventDefault();
    history.pushState(null, '', a.href);
    render();
});

// use params as the hook to set categories
window.addEventListener('resize', resizeAll);
window.addEventListener('popstate', render);
render();
