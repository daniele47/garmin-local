import { loadMonth } from "./utils_loader.js"
import { showLoading } from "./echarts_utils.js";
import { filterByDate, accumulateByDay } from "./utils_data.js"

export async function monthlyGraph(chart, optsFn, date = new Date(), is_daily = false) {
    // show loading animation
    showLoading(chart)

    try {
        // load monthly data

        const start = is_daily ? new Date(date.getFullYear(), date.getMonth(), date.getDate(), 0, 0, 0) : new Date(date.getFullYear(), date.getMonth(), 1, 0, 0, 0);
        const end = is_daily ? new Date(date.getFullYear(), date.getMonth(), date.getDate(), 23, 59, 59) : new Date(date.getFullYear(), date.getMonth() + 1, 0, 23, 59, 59);
        const period = is_daily ? "Day" : "Month"
        const fmt_date = is_daily ?
            `${date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric', day: 'numeric', weekday: 'long' })}` :
            `${date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}`
        const opts = optsFn(await loadMonth(date), (arr, cumDaily = false) => {
            const filtered = filterByDate(arr, start, end, !cumDaily)
            return cumDaily ? accumulateByDay(filtered) : filtered
        })

        // update chart
        chart.setOption({
            animation: false,
            dataZoom: [{ type: 'inside', filterMode: 'none' }],
            legend: {},
            title: { text: `${fmt_date}` },
            toolbox: [{
                right: 0,
                feature: {
                    dataZoom: { yAxisIndex: "none" },
                    restore: {},
                    saveAsImage: {},
                }
            },
            {
                left: 0,
                feature: {
                    myPrev: {
                        title: `Prev ${period}`,
                        icon: 'path://M15,0 L0,15 L15,30 Z',
                        onclick: () => {
                            date = new Date(date.getFullYear(), date.getMonth() + (is_daily ? 0 : -1), is_daily ? date.getDate() - 1 : 1);
                            monthlyGraph(chart, optsFn, date, is_daily)
                        }
                    },
                    myToggle: {
                        show: true,
                        title: 'Toggle Day/Month',
                        icon: 'path://M4,4 L14,4 L14,14 L4,14 Z M18,4 L28,4 L28,14 L18,14 Z M4,18 L14,18 L14,28 L4,28 Z M18,18 L28,18 L28,28 L18,28 Z',
                        onclick: () => {
                            date = new Date(date.getFullYear(), date.getMonth(), 1)
                            monthlyGraph(chart, optsFn, date, !is_daily)
                        }
                    },
                    myPickDate: {
                        show: true, title: `Pick ${period}`, icon: 'path://M2,4 L28,4 L28,28 L2,28 Z M2,10 L28,10 M8,2 L8,6 M22,2 L22,6',
                        onclick: () => {
                            const def = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}` + (is_daily ? `-${String(date.getDate()).padStart(2, '0')}` : '');
                            const label = is_daily ? 'Date (YYYY-MM-DD)' : 'Month (YYYY-MM)';
                            const s = prompt(label, def);
                            if (s === null) return;

                            if (s == "") {
                                const now = new Date()
                                if (now.getFullYear() == date.getFullYear() && now.getMonth() == date.getMonth()) {
                                    if ((is_daily && now.getDate() == date.getDate()) || !is_daily) return
                                }
                                date = now
                            }
                            else if (is_daily) {
                                const parts = s.split('-').map(Number);
                                const [y, m, d] = parts;
                                if (!y || !m || !d || m < 1 || m > 12 || d < 1 || d > 31) {
                                    console.warn(`Invalid date: "${s}"`);
                                    return;
                                }
                                if (y === date.getFullYear() && m - 1 === date.getMonth() && d === date.getDate()) return;
                                date = new Date(y, m - 1, d);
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

                            monthlyGraph(chart, optsFn, date, is_daily);
                        }
                    },
                    myNext: {
                        title: `Next ${period}`, icon: 'path://M0,0 L15,15 L0,30Z',
                        onclick: () => {
                            date = new Date(date.getFullYear(), date.getMonth() + (is_daily ? 0 : 1), is_daily ? date.getDate() + 1 : 1);
                            monthlyGraph(chart, optsFn, date, is_daily)
                        }
                    },
                },
            },
            ],
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'time', min: start.getTime(), max: end.getTime() },
            yAxis: { type: 'value' },
            ...opts,
        }, { replaceMerge: ['toolbox', 'dataZoom'] });
    }

    finally {
        // hide loading animation
        chart.hideLoading();
    }
}

