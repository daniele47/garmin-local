import { loadMonth } from "./utils_loader.js"
import { filterByDate, accumulateByDay } from "./utils_data.js"

export function showLoading(chart) {
    chart.showLoading({
        maskColor: 'rgba(0, 0, 0, 0.25)',
        text: '',
        spinnerRadius: 30,
        lineWidth: 5,
        color: '#fff'
    });
}

export function generateCustomAreaOpts(clampDateFn, timeRange = 1000 * 60 * 60 * 24) {
    return {
        type: 'custom', clip: true, label: { show: true, position: "top", color: "#ccc" }, tooltip: { trigger: 'none', },
        renderItem: (_, api) => {
            const startDate = new Date(api.value(0))
            const endDate = new Date(startDate.getTime() + timeRange)
            const clampedStart = clampDateFn(startDate)
            const clampedEnd = clampDateFn(endDate)
            const value = api.value(1);
            const start = api.coord([clampedStart, value]);
            const end = api.coord([clampedEnd, value]);
            const zero = api.coord([clampedStart, 0]);
            return {
                type: 'rect',
                shape: {
                    x: start[0],
                    y: start[1],
                    width: end[0] - start[0],
                    height: zero[1] - start[1]
                },
                style: api.style()
            };
        }
    }
}

export async function monthlyGraph(chart, optsFn, date = new Date()) {
    // show loading animation
    showLoading(chart)

    try {
        // graph cache
        const DEFAULT_LEGEND_SELECTED = { days: false }
        chart._monthly_cache ??= { init: false, legendSelected: { ...DEFAULT_LEGEND_SELECTED } }
        chart._monthly_cache.loadCache = () => {
            chart.setOption({ legend: { selected: { ...chart._monthly_cache.legendSelected } } })
        }
        if (!chart._monthly_cache.init) {
            chart.on('legendselectchanged', (e) => {
                chart._monthly_cache.legendSelected = { ...e.selected }
            });
            chart.on('restore', () => {
                chart._monthly_cache.legendSelected = { ...DEFAULT_LEGEND_SELECTED };
                chart._monthly_cache.loadCache()
            });
            chart._monthly_cache.init = true
        }

        // load monthly data
        const start = new Date(date.getFullYear(), date.getMonth(), 1, 0, 0, 0)
        const end = new Date(date.getFullYear(), date.getMonth() + 1, 0, 23, 59, 59)
        const fmt_date = `${date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}`
        const opts = optsFn(await loadMonth(date), (arr, cumDaily = false) => {
            const filtered = filterByDate(arr, start, end, !cumDaily)
            return cumDaily ? accumulateByDay(filtered) : filtered
        }, (date) => new Date(Math.max(start.getTime(), Math.min(end.getTime(), new Date(date).getTime()))))

        // tweaks on input data
        const days = [];
        const mondays = [];
        const d = new Date(start);
        while (d <= end) {
            if (d.getDay() === 1) mondays.push(d.getTime());
            days.push(d.getTime());
            d.setDate(d.getDate() + 1);
        }
        opts.series ??= [];
        opts.series.push(
            {
                type: 'scatter', data: [], silent: true, name: "days", color: ["#5ab0e0"],
                markLine: {
                    symbol: 'circle', label: { show: false },
                    lineStyle: { width: 2, type: 'solid', opacity: 0.45 },
                    data: days.map(t => ({ xAxis: t })),
                },
            },
            {
                type: 'scatter', data: [], silent: true, name: "weeks", color: ["#a5d0ea"],
                markLine: {
                    symbol: 'diamond', label: { show: false },
                    lineStyle: { width: 2, type: 'solid', opacity: 0.9 },
                    data: mondays.map(t => ({ xAxis: t })),
                },
            },
        );

        // update chart
        chart.setOption({
            animation: false,
            dataZoom: [{ type: 'inside', filterMode: 'none' }],
            legend: {},
            title: { text: `${fmt_date}` },
            toolbox: [{
                right: 0,
                feature: {
                    restore: {},
                    dataView: { readOnly: true },
                    myFilterMode: {
                        title: 'Toggle filter',
                        icon: 'path://M2,6 L22,6 L14,15 L14,24 L10,21 L10,15 Z',
                        onclick: () => {
                            const currentZoom = chart.getOption().dataZoom?.[0];
                            const isFilter = currentZoom?.filterMode === 'filter';
                            const newMode = isFilter ? 'none' : 'filter';
                            chart.setOption({
                                toolbox: [{ feature: { myFilterMode: { iconStyle: { opacity: newMode === 'filter' ? 0.5 : 1 } } } }],
                                dataZoom: [{ type: 'inside', filterMode: newMode, ...(currentZoom?.start != null ? { start: currentZoom.start, end: currentZoom.end } : {}) }],
                            });
                        }
                    }
                }
            },
            {
                left: 0,
                feature: {
                    myPrev: {
                        title: 'Prev month',
                        icon: 'path://M15,0 L0,15 L15,30 Z',
                        onclick: () => { monthlyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth() - 1, 1)) }
                    },
                    myPickDate: {
                        show: true, title: `Pick Month`, icon: 'path://M2,4 L28,4 L28,28 L2,28 Z M2,10 L28,10 M8,2 L8,6 M22,2 L22,6',
                        onclick: () => {
                            const s = prompt('Month (YYYY-MM)', `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`)
                            if (s === null) return;

                            if (s == "") {
                                const now = new Date()
                                if (now.getFullYear() == date.getFullYear() && now.getMonth() == date.getMonth()) return
                                date = now
                            } else {
                                const parts = s.split('-').map(Number);
                                const [y, m] = parts;
                                if (!y || !m || m < 1 || m > 12) {
                                    console.warn(`Invalid month: "${s}"`);
                                    return;
                                }
                                if (y === date.getFullYear() && m - 1 === date.getMonth()) return;
                                date = new Date(y, m - 1, 1);
                            }

                            monthlyGraph(chart, optsFn, date);
                        }
                    },
                    myNext: {
                        title: 'Next month', icon: 'path://M0,0 L15,15 L0,30Z',
                        onclick: () => { monthlyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth() + 1, 1)) }
                    },
                },
            },
            ],
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'time', min: start.getTime(), max: end.getTime(), splitLine: { show: true } },
            yAxis: { type: 'value' },
            ...opts,
        }, { notMerge: true });

        // load cached options
        chart._monthly_cache.loadCache()
    }

    finally {
        // hide loading animation
        chart.hideLoading();
    }
}

