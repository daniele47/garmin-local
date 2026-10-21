import { createGraph, destroyAllGraphs, resizeAll } from "/scripts/echarts_utils.js"
import { monthlyGraph, generateCustomAreaOpts } from "/scripts/echarts_templates.js"
import { mergeEntries, reduceByDay, reduceByWeek } from "/scripts/utils_data.js"

// customize categories
const FRAGMENT_SEP = '@'
const CATEGORIES = {
    "health": ["heart-rate", "stress", "respiration-rate", "oxygen-saturation", "heart-rate-variancy"],
    "movement": ["steps", "floors", "intensity-minutes", "calories", "altitude"],
}
const NAMES = {
    "health": "Health", "movement": "Movement", "heart-rate": "Heart rate", "heart-rate-variancy": "Heart rate variancy",
    "respiration-rate": "Respiration rate", "steps": "Steps", "floors": "Floors", "oxygen-saturation": "Oxygen Saturation",
    "intensity-minutes": "Intensity minutes", "calories": "Calories", "altitude": "Altitude", "stress": "Stress",
};
const COLORS = {
    red: "red",
    orange: "#ff994d",
    yellow: "#b6d634",
    blue: "#5070dd",
    dark_blue: "#505372"
}

// utility methods
function renderGraphs(cat, sub) {
    let main = document.getElementById("main")
    destroyAllGraphs()

    if (cat === "health") {
        if (sub === "heart-rate") {
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.heart_rate ?? {});
                const data2 = Object.entries(monthlyData?.monitoring?.current_day_resting_heart_rate ?? {});
                const data3 = Object.entries(monthlyData?.monitoring?.total_resting_heart_rate ?? {});
                return {
                    color: [COLORS.orange, COLORS.blue, COLORS.dark_blue],
                    series: [
                        { type: 'line', showSymbol: false, data: processData(data1), name: 'Heart rate', markLine: { data: [{ type: 'max' }, { type: 'min' }] } },
                        { type: 'line', showSymbol: false, data: processData(data2), name: 'Current day resting heart rate' },
                        { type: 'line', showSymbol: false, data: processData(data3), name: 'Total resting heart rate' },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} bpm`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} bpm" } },
                }
            })
        } else if (sub === "stress") {
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.stress_level ?? {});
                const data2 = Object.entries(monthlyData?.monitoring?.body_battery ?? {});
                return {
                    color: [COLORS.orange, COLORS.blue],
                    series: [
                        { id: "stress", type: 'line', showSymbol: false, data: processData(data1), name: 'Stress rate', large: true },
                        { type: 'line', showSymbol: false, data: processData(data2), name: 'Body battery' },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} %`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} %" } },
                }
            })
        } else if (sub === "respiration-rate") {
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.respiration_rate ?? {});
                return {
                    color: [COLORS.blue],
                    series: [
                        { id: "respiration", type: 'line', showSymbol: false, data: processData(data1), name: 'Respiration rate', markLine: { data: [{ type: 'max' }, { type: 'min' }] }, large: true }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} br/min`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} br/min" } },
                }
            })
        } else if (sub === "oxygen-saturation") {
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.oxygen_saturation ?? {});
                return {
                    color: [COLORS.blue],
                    series: [
                        { type: 'line', showSymbol: false, data: processData(data1), name: 'Oxygen saturation', markLine: { data: [{ type: 'max' }, { type: 'min' }] } }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} %`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} %" }, min: Math.floor(Math.min(...data1.map(([, value]) => value)) / 10) * 10, },
                }
            })
        } else if (sub === "heart-rate-variancy") {
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData) => {
                const data1 = (monthlyData?.hrv ?? []);
                const data2 = processData(data1.flatMap(i => Object.entries(i.values)));
                const data3 = data1.map(item => {
                    const entries = Object.entries(item.values ?? {});
                    if (!entries.length) return null;
                    const timestamps = entries.map(([ts]) => new Date(ts).getTime());
                    const values = entries.map(([, value]) => Number(value));
                    return [
                        (Math.min(...timestamps) + Math.max(...timestamps)) / 2,
                        values.reduce((sum, v) => sum + v, 0) / values.length
                    ];
                }).filter(Boolean);
                return {
                    color: [COLORS.blue, COLORS.orange],
                    series: [
                        { type: 'line', showSymbol: false, data: data2, name: 'Heart rate variancy', markLine: { data: [{ type: 'max' }, { type: 'min' }] } },
                        { type: 'line', showSymbol: false, data: data3, name: 'Heart rate variancy averages' }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} ms`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} ms" } },
                }
            })
        }
    } else if (cat === "movement") {
        if (sub === "steps") {
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData, clampDate) => {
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
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData, clampDate) => {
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
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData, clampDate) => {
                const tmp2 = Object.entries(monthlyData?.monitoring?.moderate_activity_minutes ?? {});
                const tmp3 = Object.entries(monthlyData?.monitoring?.vigorous_activity_minutes ?? {}).map(([date, value]) => [date, value * 2]);
                const data1 = processData(mergeEntries(tmp2, tmp3), true)
                const data2 = processData(tmp2, true)
                const data3 = processData(tmp3, true)
                const data4 = reduceByDay(data1, Math.max)
                const data5 = reduceByWeek(data4, (a, b) => a + b)
                return {
                    color: [COLORS.blue, COLORS.yellow, COLORS.orange, COLORS.dark_blue],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Intensity minutes' },
                        { type: 'line', showSymbol: false, data: data2, name: 'Moderate intensity minutes' },
                        { type: 'line', showSymbol: false, data: data3, name: 'Vigorous intensity minutes' },
                        { ...generateCustomAreaOpts(clampDate), data: data4, name: 'Daily intensity minutes', markLine: { data: [{ type: 'max' }, { type: 'average' }] } },
                        { ...generateCustomAreaOpts(clampDate, 1000 * 60 * 60 * 24 * 7), name: 'Weekly intensity minutes', data: data5, itemStyle: { opacity: 0.2 } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} min`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} min" } },
                }
            })
        } else if (sub === "calories") {
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData, clampDate) => {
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
            const chart = createGraph(main)
            monthlyGraph(chart, (monthlyData, processData) => {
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
        a.href = '#' + c;
        a.textContent = NAMES[c];
        catBar.appendChild(a);
    }

    // populate subcategories
    subBar.innerHTML = '<span class="label">Subcategories</span>';
    (CATEGORIES[cat] || []).forEach(s => {
        const a = document.createElement('a');
        a.className = 'item' + (s === sub ? ' active' : '');
        a.href = '#' + cat + FRAGMENT_SEP + s;
        a.textContent = NAMES[s];
        subBar.appendChild(a);
    });
}

function render() {
    let [cat, sub] = location.hash.slice(1).split(FRAGMENT_SEP);
    render.cache ??= {}

    // restore cached subcategory if missing
    if (!cat || !Object.hasOwn(CATEGORIES, cat)) cat = render.cache.cat ?? Object.keys(CATEGORIES)[0]
    if (!sub || !CATEGORIES[cat].includes(sub)) sub = render.cache[cat] ?? CATEGORIES[cat][0];
    render.cache.cat = cat;
    render.cache[cat] = sub;

    // force set hash
    const hash = `#${cat}${FRAGMENT_SEP}${sub}`;
    if (location.hash !== hash) history.replaceState(history.state, '', hash)

    // render category/subcategory
    renderBars(cat, sub)
    renderGraphs(cat, sub)

    // make body visible (avoids artifacts)
    document.body.style.visibility = "";
}

// use fragments as the hook to set categories
window.addEventListener('resize', resizeAll);
window.addEventListener('hashchange', render);
window.dispatchEvent(new HashChangeEvent('hashchange'));

