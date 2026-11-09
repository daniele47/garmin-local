import { createGraph, resizeAll, destroyAllGraphs } from "/scripts/echarts_utils.js"
import { monthlyGraph, generateCustomAreaOpts } from "/scripts/echarts_templates.js"
import { mergeEntries, reduceByDay, reduceByWeek } from "/scripts/utils_data.js"
import { destroyAllTables } from "./scripts/tabulator_utils.js";
import { monthlyTable, simpleTable } from "./scripts/tabulator_templates.js";
import { dateToHourMinuteSecond, dateToYearMonthDay, secondsToHourMinuteSecond } from "./scripts/utils_time.js";
import { loadMonth } from "./scripts/utils_loader.js";

// customize categories
const HASH_SEPARATOR = "@"
const CATEGORIES = {
    "health": ["heart-rate", "stress", "respiration", "spo2", "sleep", "hrv"],
    "movement": ["steps", "floors", "intensity-minutes", "calories", "altitude"],
    "monthly_tables": ["movement", "sleep", "hrv", "activity"],
    "tables": ["sleep", "activity"],
}
const NAMES = {
    "health": "Health", "movement": "Movement", "heart-rate": "Heart rate", "hrv": "Heart rate variancy",
    "respiration": "Respiration rate", "steps": "Steps", "floors": "Floors", "spo2": "Oxygen Saturation",
    "intensity-minutes": "Intensity minutes", "calories": "Calories", "altitude": "Altitude", "stress": "Stress",
    "sleep": "Sleep", "tables": "Tables", "activity": "Activity", "monthly_tables": "Monthly Tables"
};
const COLORS = {
    red: "red",
    orange: "#ff994d",
    yellow: "#b6d634",
    blue: "#5070dd",
    dark_blue: "#505372",
    green: "#22c55e",
}
let MAIN_GRAPH = null
let MAIN_TABLE = null

function clean_main_div() {
    const old = document.getElementById("main");
    const fresh = document.createElement("div");
    fresh.id = "main";
    old.replaceWith(fresh);
}

// utility methods
function renderGraphs(cat, sub) {
    if (cat === "health" || cat === "movement") {
        if (MAIN_GRAPH === null) {
            clean_main_div()
            MAIN_GRAPH = createGraph(document.getElementById("main"))
        }
        destroyAllTables()
        MAIN_TABLE = null
    } else if (cat === "tables" || cat === "monthly_tables") {
        if (MAIN_TABLE === null) {
            clean_main_div()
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
    } else if (cat === "monthly_tables") {
        if (sub === "movement") {
            monthlyTable(document.getElementById("main"), (monthlyData, processData) => {
                const metrics = {
                    steps: reduceByDay(processData(Object.entries(monthlyData?.monitoring?.steps ?? {}), true), Math.max),
                    floors_up: reduceByDay(processData(Object.entries(monthlyData?.monitoring?.floors_up ?? {}), true), Math.max),
                    floors_down: reduceByDay(processData(Object.entries(monthlyData?.monitoring?.floors_down ?? {}), true), Math.max),
                    mod_intensity_min: reduceByDay(processData(Object.entries(monthlyData?.monitoring?.moderate_activity_minutes ?? {}), true), Math.max),
                    vig_intensity_min: reduceByDay(processData(Object.entries(monthlyData?.monitoring?.vigorous_activity_minutes ?? {}), true), Math.max),
                    calories: reduceByDay(processData(Object.entries(monthlyData?.monitoring?.calories ?? {}), true), Math.max),
                };
                const dataMap = new Map();
                for (const [metric, entries] of Object.entries(metrics)) {
                    for (const [date, value] of entries) {
                        const key = date.toISOString().slice(0, 10);
                        if (!dataMap.has(key)) {
                            dataMap.set(key, { date });
                        }
                        dataMap.get(key)[metric] = value;
                    }
                }
                const data = [...dataMap.values()].sort((a, b) => a.date - b.date);
                for (const row of dataMap.values()) {
                    for (const metric of Object.keys(metrics)) {
                        row[metric] ??= 0;
                    }
                    row.intensity_min = row.mod_intensity_min + 2 * row.vig_intensity_min;
                }

                return {
                    layout: "fitColumns",
                    columns: [
                        {
                            title: "Date", field: "date", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) }
                        },
                        { title: "Steps", field: "steps" },
                        { title: "Floors up", field: "floors_up" },
                        { title: "Floors down", field: "floors_down" },
                        { title: "Moderate Intensity minutes", field: "mod_intensity_min" },
                        { title: "Vigorous Intensity minutes", field: "vig_intensity_min" },
                        { title: "Intensity minutes", field: "intensity_min" },
                        { title: "Calories", field: "calories" },
                    ],
                    data
                }
            })
        } else if (sub === "sleep") {
            monthlyTable(document.getElementById("main"), (monthlyData, processData) => {
                const filteredSleeps = (monthlyData?.sleep ?? []).filter(s => s.levels.length)
                const sleeps = processData(filteredSleeps
                    .map((e, idk) => {
                        e.start = new Date(e.levels.at(0).time_range.start)
                        e.end = new Date(e.levels.at(-1).time_range.end)
                        if (idk > 0) e.uptime = e.start - new Date(filteredSleeps[idk - 1].levels.at(-1).time_range.end)
                        return [new Date(e.start), e]
                    }))
                const total_sleep_level = function(levels, level_kind) {
                    return secondsToHourMinuteSecond(levels.filter(i => i.value === level_kind).map(i => new Date(i.time_range.end) - new Date(i.time_range.start)).reduce((acc, num) => acc + num, 0) / 1000)
                }
                const data = sleeps
                    .map(e => ({
                        start: e[1].start,
                        end: e[1].end,
                        duration: secondsToHourMinuteSecond((e[1].end - e[1].start) / 1000),
                        uptime: secondsToHourMinuteSecond(e[1].uptime / 1000),
                        score: e[1].stats.overall_sleep_score,
                        awake_dur: total_sleep_level(e[1].levels, "awake"),
                        rem_dur: total_sleep_level(e[1].levels, "rem"),
                        light_dur: total_sleep_level(e[1].levels, "light"),
                        deep_dur: total_sleep_level(e[1].levels, "deep"),
                    }))
                console.log(data)
                return {
                    layout: "fitColumns",
                    columns: [
                        {
                            title: "Start", field: "start", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        {
                            title: "End", field: "end", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        { title: "Duration", field: "duration" },
                        { title: "Uptime", field: "uptime" },
                        { title: "Score", field: "score" },
                        { title: "Awake duration", field: "awake_dur" },
                        { title: "Rem duration", field: "rem_dur" },
                        { title: "Light duration", field: "light_dur" },
                        { title: "Deep duration", field: "deep_dur" },
                    ],
                    data,
                }
            })
        } else if (sub == "hrv") {
            monthlyTable(document.getElementById("main"), (monthlyData, processData) => {
                const filteredHrvs = (monthlyData?.hrv ?? []).filter(s => s.values)
                const hrvs = processData(filteredHrvs.map(e => {
                    e.values_arr = Object.entries(e.values)
                    e.start = new Date(e.values_arr.at(0)[0])
                    e.end = new Date(e.values_arr.at(-1)[0])
                    return [new Date(e.start), e]
                }))
                const data = hrvs.map(e => ({
                    start: e[1].start,
                    end: e[1].end,
                    status: e[1].stats.status,
                    weekly_average: e[1].stats.weekly_average,
                    low_upper: e[1].stats.baseline_low_upper,
                    bal_lower: e[1].stats.baseline_balanced_lower,
                    bal_upper: e[1].stats.baseline_balanced_upper,
                    last_night_5_min_hig: e[1].stats.last_night_5_min_high,
                    last_night_average: e[1].stats.last_night_average,
                }))
                console.log(data)
                return {
                    layout: "fitColumns",
                    columns: [
                        {
                            title: "Start", field: "start", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        {
                            title: "End", field: "end", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        {
                            title: "Status", field: "status",
                            sorter: (a, b) => {
                                const order = { none: 0, low: 1, unbalanced: 2, balanced: 3 };
                                return order[a] - order[b];
                            }
                        },
                        { title: "Weekly average", field: "weekly_average" },
                        { title: "Baseline low upper", field: "low_upper" },
                        { title: "Baseline balanced lower", field: "bal_lower" },
                        { title: "Baseline balanced upper", field: "bal_upper" },
                        { title: "Last night average", field: "last_night_average" },
                        { title: "Last night max", field: "last_night_5_min_hig" },
                    ],
                    data,
                }
            })
        } else if (sub == "activity") {
            monthlyTable(document.getElementById("main"), (monthlyData, processData) => {
                const activities = processData((monthlyData?.activity ?? []).map(e => {
                    e.start = new Date(e.sessions.at(0).time_range.start)
                    e.end = new Date(e.sessions.at(-1).time_range.end)
                    return [new Date(e.start), e]
                }))
                const sessions = activities.flatMap(([a, b]) => {
                    const arrays = []
                    for (const session of b.sessions) { arrays.push([a, b, session]) }
                    return arrays
                })
                const data = sessions.map(e => ({
                    name: e[2].extras.name,
                    city: e[2].extras.city,
                    svg_breadcumbs: e[2].extras.svg_breadcumbs,
                    country: e[2].extras.country,
                    start: new Date(e[2].time_range.start),
                    end: new Date(e[2].time_range.end),
                    sport: e[2].sport,
                    duration: secondsToHourMinuteSecond(e[2].total_time),
                    timer: secondsToHourMinuteSecond(e[2].total_timer_time),
                    moving_dur: secondsToHourMinuteSecond(e[2].total_moving_time),
                    distance: (e[2].total_distance / 1000).toFixed(3),
                    avg_speed: e[2].avg_timer_speed,
                    avg_moving_speed: e[2].avg_moving_speed,
                    max_speed: e[2].max_speed,
                    avg_heart_rate: e[2].avg_heart_rate,
                    min_altitude: Math.round(e[2].min_altitude),
                    max_altitude: Math.round(e[2].max_altitude),
                    tot_ascent: Math.round(e[2].total_ascent),
                    tot_descent: Math.round(e[2].total_descent),
                    tot_calories: e[2].total_calories,
                    tot_an_train_effect: e[2].total_anaerobic_training_effect,
                    tot_ae_train_effect: e[2].total_aerobic_training_effect,
                }))
                console.log(data)
                return {
                    layout: "fitDataTable",
                    columns: [
                        {
                            title: "Path",
                            field: "svg_breadcumbs",
                            formatter: function(cell) {
                                return cell.getValue()
                                    .replace(/<svg([^>]*)>/, '<svg$1 style="width:50px;height:50px;display:block;">')
                                    .replace(/stroke="black"/g, 'stroke="pink"');
                            }
                        },
                        { title: "Sport", field: "sport" },
                        { title: "City", field: "city" },
                        { title: "Country", field: "country" },
                        {
                            title: "Start", field: "start", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        {
                            title: "End", field: "end", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        { title: "Distance", field: "distance" },
                        { title: "Timer", field: "timer" },
                        { title: "Moving Time", field: "moving_dur" },
                        { title: "Avg speed", field: "avg_speed", formatter: cell => (cell.getValue() * 3.6).toFixed(2) },
                        { title: "Avg moving speed", field: "avg_moving_speed", formatter: cell => (cell.getValue() * 3.6).toFixed(2) },
                        { title: "Max speed", field: "max_speed", formatter: cell => (cell.getValue() * 3.6).toFixed(2) },
                        { title: "Avg heart rate", field: "avg_heart_rate" },
                        { title: "Ascent", field: "tot_ascent" },
                        { title: "Descent", field: "tot_descent" },
                        { title: "Calories", field: "tot_calories" },
                        { title: "Anaerobic", field: "tot_an_train_effect" },
                        { title: "Aerobic", field: "tot_ae_train_effect" },
                    ],
                    data,
                }
            })
        }
    } else if (cat === "tables") {
        if (sub === "sleep") {
            loadMonth("all_sleeps").then(d => {
                const filteredSleeps = (d?.sleep ?? []).filter(s => s.levels.length)
                const sleeps = filteredSleeps
                    .map((e, idk) => {
                        e.start = new Date(e.levels.at(0).time_range.start)
                        e.end = new Date(e.levels.at(-1).time_range.end)
                        if (idk > 0) e.uptime = e.start - new Date(filteredSleeps[idk - 1].levels.at(-1).time_range.end)
                        return [new Date(e.start), e]
                    })
                const total_sleep_level = function(levels, level_kind) {
                    return secondsToHourMinuteSecond(levels.filter(i => i.value === level_kind).map(i => new Date(i.time_range.end) - new Date(i.time_range.start)).reduce((acc, num) => acc + num, 0) / 1000)
                }
                const data = sleeps
                    .map(e => ({
                        start: e[1].start,
                        end: e[1].end,
                        duration: secondsToHourMinuteSecond((e[1].end - e[1].start) / 1000),
                        uptime: secondsToHourMinuteSecond(e[1].uptime / 1000),
                        score: e[1].stats.overall_sleep_score,
                        awake_dur: total_sleep_level(e[1].levels, "awake"),
                        rem_dur: total_sleep_level(e[1].levels, "rem"),
                        light_dur: total_sleep_level(e[1].levels, "light"),
                        deep_dur: total_sleep_level(e[1].levels, "deep"),
                    }))
                console.log(data)
                simpleTable(document.getElementById("main"), {
                    layout: "fitColumns",
                    pagination: true,
                    paginationSize: 30,
                    columns: [
                        {
                            title: "Start", field: "start", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        {
                            title: "End", field: "end", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        { title: "Duration", field: "duration" },
                        { title: "Uptime", field: "uptime" },
                        { title: "Score", field: "score" },
                        { title: "Awake duration", field: "awake_dur" },
                        { title: "Rem duration", field: "rem_dur" },
                        { title: "Light duration", field: "light_dur" },
                        { title: "Deep duration", field: "deep_dur" },
                    ],
                    data,
                })
            })
        }
        else if (sub === "activity") {
            loadMonth("all_activities").then(d => {
                const activities = (d?.activity ?? []).map(e => {
                    e.start = new Date(e.sessions.at(0).time_range.start)
                    e.end = new Date(e.sessions.at(-1).time_range.end)
                    return [new Date(e.start), e]
                })
                const sessions = activities.flatMap(([a, b]) => {
                    const arrays = []
                    for (const session of b.sessions) { arrays.push([a, b, session]) }
                    console.log(arrays[0][2])
                    return arrays
                })
                const data = sessions.map(e => ({
                    name: e[2].extras.name,
                    city: e[2].extras.city,
                    svg_breadcumbs: e[2].extras.svg_breadcumbs,
                    country: e[2].extras.country,
                    start: new Date(e[2].time_range.start),
                    end: new Date(e[2].time_range.end),
                    sport: e[2].sport,
                    duration: secondsToHourMinuteSecond(e[2].total_time),
                    timer: secondsToHourMinuteSecond(e[2].total_timer_time),
                    moving_dur: secondsToHourMinuteSecond(e[2].total_moving_time),
                    distance: (e[2].total_distance / 1000).toFixed(3),
                    avg_speed: e[2].avg_speed,
                    avg_timer_speed: e[2].avg_timer_speed,
                    avg_moving_speed: e[2].avg_moving_speed,
                    max_speed: e[2].max_speed,
                    avg_heart_rate: e[2].avg_heart_rate,
                    max_heart_rate: e[2].max_heart_rate,
                    min_altitude: Math.round(e[2].min_altitude),
                    max_altitude: Math.round(e[2].max_altitude),
                    tot_ascent: Math.round(e[2].total_ascent),
                    tot_descent: Math.round(e[2].total_descent),
                    tot_calories: e[2].total_calories,
                    tot_an_train_effect: e[2].total_anaerobic_training_effect,
                    tot_ae_train_effect: e[2].total_aerobic_training_effect,
                }))
                simpleTable(document.getElementById("main"), {
                    layout: "fitDataTable",
                    pagination: true,
                    paginationSize: 15,
                    columns: [
                        {
                            title: "Path",
                            field: "svg_breadcumbs",
                            formatter: function(cell) {
                                return cell.getValue()
                                    .replace(/<svg([^>]*)>/, '<svg$1 style="width:40px;height:40px;display:block;">')
                                    .replace(/stroke="black"/g, 'stroke="pink"');
                            }
                        },
                        { title: "Sport", field: "sport" },
                        { title: "City", field: "city" },
                        { title: "Country", field: "country" },
                        {
                            title: "Start", field: "start", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        {
                            title: "End", field: "end", sorter: (a, b) => a.getTime() - b.getTime(),
                            formatter: cell => { return dateToYearMonthDay(cell.getValue()) + " " + dateToHourMinuteSecond(cell.getValue()) }
                        },
                        { title: "Distance", field: "distance" },
                        { title: "Duration", field: "duration" },
                        { title: "Timer", field: "timer" },
                        { title: "Moving Time", field: "moving_dur" },
                        { title: "Avg speed", field: "avg_speed", formatter: cell => (cell.getValue() * 3.6).toFixed(2) },
                        { title: "Avg timer speed", field: "avg_timer_speed", formatter: cell => (cell.getValue() * 3.6).toFixed(2) },
                        { title: "Avg moving speed", field: "avg_moving_speed", formatter: cell => (cell.getValue() * 3.6).toFixed(2) },
                        { title: "Max speed", field: "max_speed", formatter: cell => (cell.getValue() * 3.6).toFixed(2) },
                        { title: "Avg heart rate", field: "avg_heart_rate" },
                        { title: "Max heart rate", field: "max_heart_rate" },
                        { title: "Ascent", field: "tot_ascent" },
                        { title: "Descent", field: "tot_descent" },
                        { title: "Min altitude", field: "min_altitude" },
                        { title: "Max altitude", field: "max_altitude" },
                        { title: "Calories", field: "tot_calories" },
                        { title: "Anaerobic", field: "tot_an_train_effect" },
                        { title: "Aerobic", field: "tot_ae_train_effect" },
                    ],
                    data,
                })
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
        a.href = '#' + [c, '' || ''].join(HASH_SEPARATOR);
        a.textContent = NAMES[c];
        catBar.appendChild(a);
    }

    // populate subcategories
    subBar.innerHTML = '<span class="label">Subcategories</span>';
    (CATEGORIES[cat] || []).forEach(s => {
        const a = document.createElement('a');
        a.className = 'item' + (s === sub ? ' active' : '');
        a.href = '#' + [cat, s || ''].join(HASH_SEPARATOR);
        a.textContent = NAMES[s];
        subBar.appendChild(a);
    });
}


function render() {
    const parts = location.hash.slice(1).split(HASH_SEPARATOR);
    let [cat, sub] = parts;

    render.cache ??= {}

    // restore cached subcategory if missing
    if (!cat || !Object.hasOwn(CATEGORIES, cat)) cat = render.cache.cat ?? Object.keys(CATEGORIES)[0]
    if (!sub || !CATEGORIES[cat].includes(sub)) sub = render.cache[cat] ?? CATEGORIES[cat][0];
    render.cache.cat = cat;
    render.cache[cat] = sub;

    // force set hash
    const hash = '#' + [cat, sub].join(HASH_SEPARATOR);
    if (location.pathname + location.search + location.hash !== `${location.pathname}${hash}`) history.replaceState(history.state, '', `${location.pathname}${hash}`);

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
