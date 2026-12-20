import { Tabulator } from "/vendor/tabulator/tabulator.esm.min.js"
import { createGraph, resizeAll, destroyAllGraphs } from "/scripts/echarts_utils.js"
import { monthlyGraph, generateCustomAreaOpts } from "/scripts/echarts_templates.js"
import { mergeEntries, reduceByDay, reduceByWeek } from "/scripts/utils_data.js"
import { destroyAllTables } from "./scripts/tabulator_utils.js";
import { dateFilter, durationBottomCalcSum, durationBottomCalcAvg, durationFilter, monthlyTable, numericFilter, regexFilter, simpleTable, bottomCalcMin, bottomCalcMax, uniqueBottomCalc, dateSorter } from "./scripts/tabulator_templates.js";
import { dateToHourMinuteSecond, dateToYearMonthDay, secondsToHourMinuteSecond } from "./scripts/utils_time.js";
import { loadMonth } from "./scripts/utils_loader.js";
import { accumulateByDay } from "./scripts/utils_data.js";
import { dailyGraph, weeklyGraph } from "./scripts/echarts_templates.js";
import { LocalStorage } from "./scripts/utils_localstorage.js";

// customize categories
const HASH_SEPARATOR = "@"
const CATEGORIES = {
    "daily_health": ["heart-rate", "stress", "respiration", "spo2", "sleep", "hrv"],
    "weekly_health": ["heart-rate", "stress", "respiration", "spo2", "sleep", "hrv"],
    "monthly_health": ["heart-rate", "stress", "respiration", "spo2", "sleep", "hrv"],
    "daily_movement": ["steps", "floors", "intensity-minutes", "calories", "altitude"],
    "weekly_movement": ["steps", "floors", "intensity-minutes", "calories", "altitude"],
    "monthly_movement": ["steps", "floors", "intensity-minutes", "calories", "altitude"],
    "tables": ["movement", "sleep", "hrv", "activity", "activity-svg"],
    "all_tables": ["movement", "sleep", "hrv", "activity", "activity-svg"],
}
const NAMES = {
    "health": "Health", "movement": "Movement", "heart-rate": "Heart-Rate", "hrv": "Heart-Rate-Variancy",
    "respiration": "Respiration-rate", "steps": "Steps", "floors": "Floors", "spo2": "Oxygen-Saturation",
    "intensity-minutes": "Intensity-minutes", "calories": "Calories", "altitude": "Altitude", "stress": "Stress",
    "sleep": "Sleep", "tables": "Tables", "activity": "Activity", "all_tables": "All-Tables", "daily_tables": "Daily-Tables",
    "activity-svg": "Activity-Full", "daily_health": "Daily-Health", "daily_movement": "Daily-Movement",
    "weekly_health": "Weekly-Health", "weekly_movement": "Weekly-Movement", "monthly_health": "Monthly-Health",
    "monthly_movement": "Monthly-Movement"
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
async function renderGraphs(cat, sub) {
    if (cat.endsWith("health") || cat.endsWith("movement")) {
        if (MAIN_GRAPH === null) {
            clean_main_div()
            MAIN_GRAPH = createGraph(document.getElementById("main"))
        }
        destroyAllTables()
        MAIN_TABLE = null
    } else if (cat.endsWith("tables")) {
        clean_main_div()
        if (MAIN_GRAPH != null) {
            destroyAllGraphs()
            MAIN_GRAPH = null
        }
    }

    function activityTable(actData, processData = i => i, renderSvg = true) {
        const activities = processData((actData?.activity ?? []).map(e => {
            e.start = new Date(e.sessions.at(0).time_range.start)
            e.end = new Date(e.sessions.at(-1).time_range.end)
            return [new Date(e.start), e]
        }))
        const sessions = activities.flatMap(([a, b]) => {
            const arrays = []
            for (const session of b.sessions) { arrays.push([a, b, session]) }
            return arrays
        })
        const toKmh = v => (v == null ? null : Math.round(v * 3.6 * 100) / 100)
        const toDatetime = v => (dateToYearMonthDay(v) + " " + dateToHourMinuteSecond(v))
        const data = sessions.map(e => ({
            name: e[2].extras.name,
            city: e[2].extras.city,
            svg_breadcumbs: e[2].extras.svg_breadcumbs,
            admin1: e[2].extras.admin1,
            admin2: e[2].extras.admin2,
            admin3: e[2].extras.admin3,
            admin_cc: ((e) => {
                let admin = e[2].extras.admin1
                admin = admin ? admin : ""
                let country = e[2].extras.country
                country = country ? `(${country})` : ""
                return `${admin} ${country}`.trim()
            })(e),
            country: e[2].extras.country,
            start: toDatetime(new Date(e[2].time_range.start)),
            end: toDatetime(new Date(e[2].time_range.end)),
            sport: e[2].sport,
            duration: secondsToHourMinuteSecond(e[2].total_time),
            timer: secondsToHourMinuteSecond(e[2].total_timer_time),
            moving_dur: secondsToHourMinuteSecond(e[2].total_moving_time),
            distance: (e[2].total_distance / 1000).toFixed(3),
            avg_speed: toKmh(e[2].avg_speed),
            avg_timer_speed: toKmh(e[2].avg_timer_speed),
            avg_moving_speed: toKmh(e[2].avg_moving_speed),
            max_speed: toKmh(e[2].max_speed),
            avg_heart_rate: e[2].avg_heart_rate,
            max_heart_rate: e[2].max_heart_rate,
            min_altitude: Math.round(e[2].min_altitude),
            max_altitude: Math.round(e[2].max_altitude),
            tot_ascent: Math.round(e[2].total_ascent),
            tot_descent: Math.round(e[2].total_descent),
            tot_calories: e[2].total_calories,
            tot_an_train_effect: e[2].total_anaerobic_training_effect,
            tot_ae_train_effect: e[2].total_aerobic_training_effect,
            tot_cycles: e[2].total_cycles,
        }))
        const columns = renderSvg ? [
            {
                title: "Path",
                field: "svg_breadcumbs",
                headerSort: false,
                formatter: function(cell) {
                    const cellValue = cell.getValue()
                    return !cellValue ? cellValue : cellValue
                        .replace(/<svg([^>]*)>/, '<svg$1 style="width:60px;height:60px;display:block;">')
                        .replace(/stroke="black"/g, 'stroke="pink"');
                }
            },
            { title: "Sport", field: "sport", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "City", field: "city", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "Admin1", field: "admin1", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "Admin2", field: "admin2", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "Country", field: "country", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "Start", field: "start", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMin },
            { title: "End", field: "end", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMax },
            { title: "Duration", field: "duration", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
            { title: "Timer", field: "timer", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
            { title: "Moving Time", field: "moving_dur", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
            { title: "Distance", field: "distance", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
            { title: "Avg speed", field: "avg_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Avg timer speed", field: "avg_timer_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Avg moving speed", field: "avg_moving_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Max speed", field: "max_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Avg heart rate", field: "avg_heart_rate", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Max heart rate", field: "max_heart_rate", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Cycles", field: "tot_cycles", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Ascent", field: "tot_ascent", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
            { title: "Descent", field: "tot_descent", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
            { title: "Min altitude", field: "min_altitude", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "min" },
            { title: "Max altitude", field: "max_altitude", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Calories", field: "tot_calories", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
            { title: "Anaerobic", field: "tot_an_train_effect", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Aerobic", field: "tot_ae_train_effect", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
        ] : [
            { title: "Sport", field: "sport", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "City", field: "city", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "Admin", field: "admin_cc", headerFilter: "input", headerFilterFunc: regexFilter, bottomCalc: uniqueBottomCalc },
            { title: "Start", field: "start", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMin },
            { title: "End", field: "end", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMax },
            { title: "Timer", field: "timer", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcSum },
            { title: "Distance", field: "distance", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
            { title: "Avg timer speed", field: "avg_timer_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Max speed", field: "max_speed", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Max heart rate", field: "max_heart_rate", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
            { title: "Ascent", field: "tot_ascent", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
            { title: "Max altitude", field: "max_altitude", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "max" },
        ]
        return {
            layout: renderSvg ? "fitDataTable" : "fitColumns",
            selectableRows: true,
            rowHeader: {
                formatter: "rowSelection",
                titleFormatter: "rowSelection",
                headerSort: false,
                resizable: false,
                frozen: true,
                hozAlign: "center",
                headerHozAlign: "center",
                width: 30,
                bottomCalc: () => "",
                bottomCalcFormatter: (_) => {
                    const btn = document.createElement("button");
                    btn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>`;
                    btn.style.cssText = "background:#2C2B2B;border:1px solid #444;border-radius:4px;color:#ccc;cursor:pointer;padding:3px 6px;display:inline-flex;align-items:center;";
                    btn.addEventListener("mouseenter", () => {
                        btn.style.background = "#3a3a3a";
                        btn.style.color = "#fff";
                    });
                    btn.addEventListener("mouseleave", () => {
                        btn.style.background = "#2C2B2B";
                        btn.style.color = "#ccc";
                    });
                    btn.addEventListener("click", () => {
                        const tableElement = btn.closest(".tabulator");
                        const table = Tabulator.findTable(tableElement)[0];
                        const start_times = table.getRows("active")
                            .filter(row => row.isSelected())
                            .map(row => row.getData())
                            .map(d => d.start);
                        if (start_times.length === 0) {
                            console.warn("No activities to visualize!");
                            return;
                        }
                        sessionStorage.setItem("selected_start_times", JSON.stringify(start_times));
                        window.open("maps.html", "_blank");
                    });
                    return btn;
                }
            },
            initialSort: [{ column: "start", dir: "desc" }],
            columns: columns,
            data,
        }
    }
    function movementTable(movData, processData = i => i) {
        const metrics = {
            steps: reduceByDay(processData(Object.entries(movData?.monitoring?.steps ?? {}), true), Math.max),
            floors_up: reduceByDay(processData(Object.entries(movData?.monitoring?.floors_up ?? {}), true), Math.max),
            floors_down: reduceByDay(processData(Object.entries(movData?.monitoring?.floors_down ?? {}), true), Math.max),
            mod_intensity_min: reduceByDay(processData(Object.entries(movData?.monitoring?.moderate_activity_minutes ?? {}), true), Math.max),
            vig_intensity_min: reduceByDay(processData(Object.entries(movData?.monitoring?.vigorous_activity_minutes ?? {}), true), Math.max),
            calories: reduceByDay(processData(Object.entries(movData?.monitoring?.calories ?? {}), true), Math.max),
        };
        const dataMap = new Map();
        for (const [metric, entries] of Object.entries(metrics)) {
            for (const [date, value] of entries) {
                const key = date.toISOString().slice(0, 10);
                const fmt_date = dateToYearMonthDay(date)
                if (!dataMap.has(key)) {
                    dataMap.set(key, { date: fmt_date });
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
            initialSort: [{ column: "date", dir: "desc" }],
            columns: [
                { title: "Date", field: "date", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: v => `${uniqueBottomCalc(v)}d` },
                { title: "Steps", field: "steps", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Floors up", field: "floors_up", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Floors down", field: "floors_down", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Moderate Intensity minutes", field: "mod_intensity_min", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Vigorous Intensity minutes", field: "vig_intensity_min", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Intensity minutes", field: "intensity_min", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
                { title: "Calories", field: "calories", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "sum" },
            ],
            data
        }
    }
    function sleepTable(sleData, processData = i => i) {
        const filteredSleeps = (sleData?.sleep ?? []).filter(s => s.levels.length)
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
        const toDatetime = v => (dateToYearMonthDay(v) + " " + dateToHourMinuteSecond(v))
        const data = sleeps
            .map(e => ({
                start: toDatetime(e[1].start),
                end: toDatetime(e[1].end),
                duration: secondsToHourMinuteSecond((e[1].end - e[1].start) / 1000),
                uptime: secondsToHourMinuteSecond(e[1].uptime / 1000),
                score: e[1].stats.overall_sleep_score,
                awake_dur: total_sleep_level(e[1].levels, "awake"),
                rem_dur: total_sleep_level(e[1].levels, "rem"),
                light_dur: total_sleep_level(e[1].levels, "light"),
                deep_dur: total_sleep_level(e[1].levels, "deep"),
            }))
        return {
            layout: "fitColumns",
            initialSort: [{ column: "start", dir: "desc" }],
            columns: [
                { title: "Start", field: "start", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMin },
                { title: "End", field: "end", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMax },
                { title: "Duration", field: "duration", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcAvg },
                { title: "Uptime", field: "uptime", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcAvg },
                { title: "Score", field: "score", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Awake duration", field: "awake_dur", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcAvg },
                { title: "Rem duration", field: "rem_dur", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcAvg },
                { title: "Light duration", field: "light_dur", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcAvg },
                { title: "Deep duration", field: "deep_dur", headerFilter: "input", headerFilterFunc: durationFilter, bottomCalc: durationBottomCalcAvg },
            ],
            data,
        }

    }
    function hrvTable(hrvData, processData = i => i) {
        const filteredHrvs = (hrvData?.hrv ?? []).filter(s => s.values)
        const hrvs = processData(filteredHrvs.map(e => {
            e.values_arr = Object.entries(e.values)
            e.start = new Date(e.values_arr.at(0)[0])
            e.end = new Date(e.values_arr.at(-1)[0])
            return [new Date(e.start), e]
        }))
        const toDatetime = v => (dateToYearMonthDay(v) + " " + dateToHourMinuteSecond(v))
        const data = hrvs.map(e => ({
            start: toDatetime(e[1].start),
            end: toDatetime(e[1].end),
            status: e[1].stats.status,
            weekly_average: e[1].stats.weekly_average,
            low_upper: e[1].stats.baseline_low_upper,
            bal_lower: e[1].stats.baseline_balanced_lower,
            bal_upper: e[1].stats.baseline_balanced_upper,
            last_night_5_min_hig: e[1].stats.last_night_5_min_high,
            last_night_average: e[1].stats.last_night_average,
        }))
        return {
            layout: "fitColumns",
            initialSort: [{ column: "start", dir: "desc" }],
            columns: [
                { title: "Start", field: "start", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMin },
                { title: "End", field: "end", sorter: dateSorter, headerFilter: "input", headerFilterFunc: dateFilter, bottomCalc: bottomCalcMax },
                {
                    title: "Status", field: "status", headerFilter: "input", headerFilterFunc: regexFilter,
                    sorter: (a, b) => {
                        const order = { none: 0, low: 1, unbalanced: 2, balanced: 3 };
                        return order[a] - order[b];
                    }, bottomCalc: uniqueBottomCalc
                },
                { title: "Weekly average", field: "weekly_average", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Baseline low upper", field: "low_upper", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Baseline balanced lower", field: "bal_lower", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Baseline balanced upper", field: "bal_upper", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Last night average", field: "last_night_average", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
                { title: "Last night max", field: "last_night_5_min_hig", headerFilter: "input", headerFilterFunc: numericFilter, bottomCalc: "avg" },
            ],
            data,
        }
    }

    let timeGraph = cat.startsWith("daily") ? dailyGraph : (cat.startsWith("weekly") ? weeklyGraph : monthlyGraph)

    if (cat.endsWith("health")) {
        if (sub === "heart-rate") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData) => {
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
            }, null, sub)
        } else if (sub === "stress") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData) => {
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
            }, null, sub)
        } else if (sub === "respiration") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData) => {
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
            }, null, sub)
        } else if (sub === "spo2") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.oxygen_saturation ?? {});
                return {
                    color: [COLORS.blue],
                    series: [
                        { id: "spo2", type: 'line', showSymbol: false, data: processData(data1), name: 'Oxygen saturation', markLine: { data: [{ type: 'max' }, { type: 'min' }, { type: 'average' }] } }
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} %`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} %" }, scale: true },
                }
            }, null, sub)
        } else if (sub === "sleep") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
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
            }, null, sub)
        } else if (sub === "hrv") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData) => {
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
            }, null, sub)
        }
    } else if (cat.endsWith("movement")) {
        if (sub === "steps") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                const week_ms = 1000 * 60 * 60 * 24 * 7
                const tmpSteps = Object.entries(monthlyData?.monitoring?.steps ?? {})
                const tmpDaily = reduceByDay(tmpSteps, (a, b) => a + b)
                const data1 = processData(tmpSteps, true);
                const data2 = processData(tmpDaily)
                const data3 = processData(reduceByWeek(tmpDaily, (a, b) => a + b), false, { spanRight: week_ms - 1 })
                return {
                    color: [COLORS.blue, COLORS.dark_blue],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Steps' },
                        { ...generateCustomAreaOpts(clampDate), data: data2, name: 'Daily steps', markLine: { data: [{ type: 'average' }, { type: 'max' }] } },
                        { ...generateCustomAreaOpts(clampDate, week_ms), data: data3, name: 'Weekly steps', itemStyle: { opacity: 0.1 }, markLine: { data: [{ type: 'max' }] } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} steps`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} steps" } },
                }
            }, null, sub)
        } else if (sub === "floors") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                const week_ms = 1000 * 60 * 60 * 24 * 7
                const tmp1 = Object.entries(monthlyData?.monitoring?.floors_up ?? {})
                const tmp2 = Object.entries(monthlyData?.monitoring?.floors_down ?? {}).map(([date, value]) => [date, value * -1])
                const tmp3 = reduceByDay(tmp1, (a, b) => a + b)
                const tmp4 = reduceByDay(tmp2, (a, b) => a + b)
                const data1 = processData(tmp1, true);
                const data2 = processData(tmp2, true);
                const data3 = processData(tmp3)
                const data4 = processData(tmp4)
                const data5 = processData(reduceByWeek(tmp3, (a, b) => a + b), false, { spanRight: week_ms - 1 })
                const data6 = processData(reduceByWeek(tmp4, (a, b) => a + b), false, { spanRight: week_ms - 1 })
                const opts = generateCustomAreaOpts(clampDate);
                const wopts = generateCustomAreaOpts(clampDate, week_ms);
                return {
                    color: [COLORS.blue, COLORS.yellow, COLORS.dark_blue, COLORS.orange],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Floors up' },
                        { type: 'line', showSymbol: false, data: data2, name: 'Floors down' },
                        { ...opts, data: data3, name: 'Daily floors up', markLine: { data: [{ type: 'average' }, { type: 'max' }] } },
                        { ...opts, label: { ...opts.label, position: "bottom", }, data: data4, name: 'Daily floors down', markLine: { data: [{ type: 'average' }, { type: 'min' }] } },
                        { ...wopts, name: 'Weekly floors up', data: data5, itemStyle: { opacity: 0.1 }, markLine: { data: [{ type: 'max' }] } },
                        { ...wopts, label: { ...wopts.label, position: "bottom" }, name: 'Weekly floors down', data: data6, itemStyle: { opacity: 0.1 }, markLine: { data: [{ type: 'min' }] } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} floors`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} floors" } },
                }
            }, null, sub)
        } else if (sub === "intensity-minutes") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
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
                        { ...generateCustomAreaOpts(clampDate), data: data4, name: 'Daily intensity minutes', markLine: { data: [{ type: 'max' }, { type: 'average' }] } },
                        { ...generateCustomAreaOpts(clampDate, week_ms), name: 'Weekly intensity minutes', data: data5, itemStyle: { opacity: 0.1 }, markLine: { data: [{ type: 'max' }] } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} min`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} min" } },
                }
            }, null, sub)
        } else if (sub === "calories") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData, clampDate) => {
                const week_ms = 1000 * 60 * 60 * 24 * 7
                const tmp_calories = Object.entries(monthlyData?.monitoring?.calories ?? {})
                const tmpDaily = reduceByDay(tmp_calories, (a, b) => a + b)
                const data1 = processData(tmp_calories, true)
                const data2 = processData(tmpDaily)
                const data3 = processData(reduceByWeek(tmpDaily, (a, b) => a + b), false, { spanRight: week_ms - 1 })
                return {
                    color: [COLORS.yellow, COLORS.orange],
                    series: [
                        { type: 'line', showSymbol: false, data: data1, name: 'Calories' },
                        { ...generateCustomAreaOpts(clampDate), data: data2, name: 'Daily calories', markLine: { data: [{ type: 'average' }, { type: 'max' }] } },
                        { ...generateCustomAreaOpts(clampDate, week_ms), data: data3, name: 'Weekly calories', itemStyle: { opacity: 0.1 }, markLine: { data: [{ type: 'max' }] } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} Kcal`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} Kcal" } },
                }
            }, null, sub)
        } else if (sub === "altitude") {
            timeGraph(MAIN_GRAPH, (monthlyData, processData) => {
                const data1 = Object.entries(monthlyData?.monitoring?.altitude ?? {});
                return {
                    color: [COLORS.blue],
                    series: [
                        { type: 'line', showSymbol: false, data: processData(data1), name: 'Altitude', markLine: { data: [{ type: 'max' }, { type: 'min' }] }, areaStyle: { opacity: 0.1 } },
                    ],
                    tooltip: { trigger: 'axis', valueFormatter: v => v == null ? '—' : `${v} m`, },
                    yAxis: { type: 'value', axisLabel: { formatter: "{value} m" } },
                }
            }, null, sub)
        }
    } else if (cat === "tables" || cat == "daily_tables") {
        if (sub === "movement") {
            MAIN_TABLE = await monthlyTable(document.getElementById("main"), (monthlyData, processData) => movementTable(monthlyData, processData))
        } else if (sub === "sleep") {
            MAIN_TABLE = await monthlyTable(document.getElementById("main"), (monthlyData, processData) => sleepTable(monthlyData, processData))
        } else if (sub == "hrv") {
            MAIN_TABLE = await monthlyTable(document.getElementById("main"), (monthlyData, processData) => hrvTable(monthlyData, processData))
        } else if (sub == "activity") {
            MAIN_TABLE = await monthlyTable(document.getElementById("main"), (monthlyData, processData) => activityTable(monthlyData, processData, false))
        } else if (sub == "activity-svg") {
            MAIN_TABLE = await monthlyTable(document.getElementById("main"), (monthlyData, processData) => activityTable(monthlyData, processData, true))
        }
    } else if (cat === "all_tables") {
        if (sub === "movement") {
            const all_stats = await loadMonth("all_stats")
            MAIN_TABLE = await simpleTable(document.getElementById("main"), { ...movementTable(all_stats, i => accumulateByDay(i)), pagination: true, paginationSize: 30, paginationCounter: "rows" })
        }
        else if (sub === "sleep") {
            const all_sleeps = await loadMonth("all_sleeps")
            MAIN_TABLE = await simpleTable(document.getElementById("main"), { ...sleepTable(all_sleeps, i => i), pagination: true, paginationSize: 30, paginationCounter: "rows" })
        }
        else if (sub === "hrv") {
            const all_hrvs = await loadMonth("all_hrvs")
            MAIN_TABLE = await simpleTable(document.getElementById("main"), { ...hrvTable(all_hrvs, i => i), pagination: true, paginationSize: 30, paginationCounter: "rows" })
        }
        else if (sub === "activity") {
            const all_activities = await loadMonth("all_activities")
            MAIN_TABLE = await simpleTable(document.getElementById("main"), { ...activityTable(all_activities, i => i, false), pagination: true, paginationSize: 25, paginationCounter: "rows" })
        }
        else if (sub === "activity-svg") {
            const all_activities = await loadMonth("all_activities")
            MAIN_TABLE = await simpleTable(document.getElementById("main"), { ...activityTable(all_activities, i => i, true), pagination: true, paginationSize: 10, paginationCounter: "rows" })
        }
    }

    // hook double click quick visualization of activity tables
    if (MAIN_TABLE && sub.startsWith("activity")) {
        MAIN_TABLE.on("rowDblClick", (_, row) => {
            const start_time = row.getData().start;
            if (!start_time) return;
            sessionStorage.setItem("selected_start_times", JSON.stringify([start_time]));
            window.open("maps.html", "_blank");
        });
    }
}

function handleKeys(e) {
    // forceful cleanup
    if (e.ctrlKey && e.altKey && e.shiftKey && e.key.toLowerCase() === "p") {
        new LocalStorage().clear()
        location.reload();
    }
    // prevent bad input
    if (e.repeat) return;
    if (e.key !== "Enter") {
        if (e.ctrlKey || e.altKey || e.metaKey) return;
        if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement || e.target.isContentEditable) return;
    }
    // category and subcategory navigation
    const categoryKeys = {
        "[": -1,
        "]": 1,
        "{": -1,
        "}": 1,
    };
    const parts = location.hash.slice(1).split(HASH_SEPARATOR);
    let [cat, sub] = parts;
    if (Object.hasOwn(categoryKeys, e.key)) {
        e.preventDefault();
        const categories = Object.keys(CATEGORIES);
        if (e.key === "[" || e.key === "]") {
            const subs = CATEGORIES[cat];
            const index = subs.indexOf(sub);
            const next = (index + categoryKeys[e.key] + subs.length) % subs.length;
            sub = subs[next];
        } else {
            const index = categories.indexOf(cat);
            const next = (index + categoryKeys[e.key] + categories.length) % categories.length;
            cat = categories[next];
            sub = render.cache[cat] ?? CATEGORIES[cat][0];
        }
        location.hash = "#" + [cat, sub].join(HASH_SEPARATOR);
        return;
    }
    // normal shortcuts
    if (MAIN_GRAPH) {
        const actions = {
            ArrowLeft: "prev",
            ArrowRight: "next",
            t: "today",
            d: "pick",
            r: "restore",
            f: "toggle_filter"
        };
        const action = actions[e.key];
        if (!action || !MAIN_GRAPH.actions?.[action]) return;
        e.preventDefault();
        MAIN_GRAPH.actions[action]();
    } else if (MAIN_TABLE) {
        if (sub.startsWith("activity")) {
            const actions = {
                Enter: () => {
                    const tableElement = document.querySelectorAll("button")[0].closest(".tabulator");
                    const table = Tabulator.findTable(tableElement)[0];
                    const rows = table.getRows("active");
                    const start_times = rows
                        .filter(row => e.ctrlKey || row.isSelected())
                        .map(row => row.getData().start);
                    if (start_times.length === 0) {
                        console.warn("No activities to visualize!");
                        return;
                    }
                    sessionStorage.setItem("selected_start_times", JSON.stringify(start_times));
                    window.open("maps.html", "_blank");
                }
            }
            const action = actions[e.key]
            if (action) {
                e.preventDefault()
                action()
                return
            }
        }
        if (!cat.startsWith("all")) {
            const actions = {
                ArrowLeft: () => document.getElementById("gotoprev").click(),
                ArrowRight: () => document.getElementById("gotonext").click(),
                d: () => document.getElementById("setmonth").focus(),
                t: () => {
                    const el = document.getElementById("setmonth");
                    if (el) {
                        el.focus();
                        el.value = "";
                        el.dispatchEvent(new Event("input", { bubbles: true }));
                        el.dispatchEvent(new Event("change", { bubbles: true }));
                        el.dispatchEvent(new KeyboardEvent("keydown", {
                            key: "Enter",
                            code: "Enter",
                            bubbles: true
                        }));
                    }
                }
            }
            const action = actions[e.key]
            if (action) {
                e.preventDefault()
                action()
                return
            }
        }
        if (document.querySelector(".tabulator-paginator")) {
            const actions = {
                ArrowUp: () => document.querySelector(".tabulator-page[data-page='prev']").click(),
                ArrowDown: () => document.querySelector(".tabulator-page[data-page='next']").click(),
                Home: () => document.querySelector(".tabulator-page[data-page='first']").click(),
                End: () => document.querySelector(".tabulator-page[data-page='last']").click(),
            }
            const action = actions[e.key]
            if (action) {
                e.preventDefault()
                action()
            }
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
    const locstorage = new LocalStorage()
    const locstorage_name = "categories"
    const parts = location.hash.slice(1).split(HASH_SEPARATOR);
    let [cat, sub] = parts;

    // restore cached subcategory if missing
    render.cache ??= locstorage.get_or(locstorage_name, {})
    if (!cat || !Object.hasOwn(CATEGORIES, cat)) cat = render.cache.cat ?? Object.keys(CATEGORIES)[0]
    if (!sub || !CATEGORIES[cat].includes(sub)) sub = render.cache[cat] ?? CATEGORIES[cat][0];
    render.cache.cat = cat;
    render.cache[cat] = sub;
    locstorage.set(locstorage_name, render.cache)

    // force set hash
    const hash = '#' + [cat, sub].join(HASH_SEPARATOR);
    if (location.pathname + location.search + location.hash !== `${location.pathname}${hash}`) history.replaceState(history.state, '', `${location.pathname}${hash}`);

    // render category/subcategory
    renderBars(cat, sub);
    (async () => { await renderGraphs(cat, sub); })();

    // make body visible (avoids artifacts)
    document.body.style.visibility = "";
}

// use fragments as the hook to set categories
window.addEventListener('resize', resizeAll);
window.addEventListener("keydown", handleKeys);
window.addEventListener('hashchange', render);
window.dispatchEvent(new HashChangeEvent('hashchange'));
