import { loadMonth } from "./utils_loader.js"
import { showLoading } from "./echarts_utils.js";
import { filterByDate, accumulateByDay } from "./utils_data.js"

export async function monthlyGraph(chart, optsFn, date = new Date()) {
    // show loading animation
    showLoading(chart)

    try {
        // load monthly data

        const start = new Date(date.getFullYear(), date.getMonth(), 1, 0, 0, 0)
        const end = new Date(date.getFullYear(), date.getMonth() + 1, 0, 23, 59, 59)
        const fmt_date = `${date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}`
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
                    dataZoom: {},
                    restore: {},
                    saveAsImage: {},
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
                    dataView: { readOnly: true },
                    myNext: {
                        title: 'Next month', icon: 'path://M0,0 L15,15 L0,30Z',
                        onclick: () => { monthlyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth() + 1, 1)) }
                    },
                },
            },
            ],
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'time', min: start.getTime(), max: end.getTime(), splitLine: { show: true }, maxInterval: 24 * 60 * 60 * 1000, },
            yAxis: { type: 'value' },
            ...opts,
        }, { notMerge: true });
    }

    finally {
        // hide loading animation
        chart.hideLoading();
    }
}

