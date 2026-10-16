import { loadMonth } from "./utils_loader.js"
import { showLoading } from "./echarts_utils.js";

let month = new Date();
let is_daily = false;

export async function monthlyGraph(chart, optsFn) {
    // show loading animation
    showLoading(chart)

    try {
        // load monthly data
        const opts = optsFn(await loadMonth(month))

        const start = is_daily ? new Date(month.getFullYear(), month.getMonth(), month.getDate(), 0, 0, 0) : new Date(month.getFullYear(), month.getMonth(), 1, 0, 0, 0);
        const end = is_daily ? new Date(month.getFullYear(), month.getMonth(), month.getDate(), 23, 59, 59) : new Date(month.getFullYear(), month.getMonth() + 1, 0, 23, 59, 59);
        const period = is_daily ? "Day" : "Month"
        const fmt_date = `${month.getFullYear()}-${String(month.getMonth() + 1).padStart(2, '0')}` + (is_daily ? `-${String(month.getDate()).padStart(2, '0')}` : "")

        // update chart
        chart.setOption({
            animation: false,
            dataZoom: [{ type: 'inside', filterMode: 'none' }],
            legend: {},
            title: { text: `${fmt_date}` },
            toolbox: [{
                left: 0,
                feature: {
                    myPrev: {
                        title: `Prev ${period}`,
                        icon: 'path://M15,0 L0,15 L15,30 Z',
                        onclick: () => {
                            month = new Date(month.getFullYear(), month.getMonth() + (is_daily ? 0 : -1), is_daily ? month.getDate() - 1 : 1);
                            monthlyGraph(chart, optsFn)
                        }
                    },
                    myToggle: {
                        show: true,
                        title: 'Toggle Day/Month',
                        icon: 'path://M4,4 L14,4 L14,14 L4,14 Z M18,4 L28,4 L28,14 L18,14 Z M4,18 L14,18 L14,28 L4,28 Z M18,18 L28,18 L28,28 L18,28 Z',
                        onclick: () => {
                            is_daily = !is_daily
                            month = new Date(month.getFullYear(), month.getMonth(), 1)
                            monthlyGraph(chart, optsFn)
                        }
                    },
                    myPickDate: {
                        show: true, title: `Pick ${period}`, icon: 'path://M2,4 L28,4 L28,28 L2,28 Z M2,10 L28,10 M8,2 L8,6 M22,2 L22,6',
                        onclick: () => {
                            const def = `${month.getFullYear()}-${String(month.getMonth() + 1).padStart(2, '0')}` + (is_daily ? `-${String(month.getDate()).padStart(2, '0')}` : '');
                            const label = is_daily ? 'Date (YYYY-MM-DD)' : 'Month (YYYY-MM)';
                            const s = prompt(label, def);
                            if (s === null) return;

                            if (s == "") {
                                month = new Date()
                            }
                            else if (is_daily) {
                                const parts = s.split('-').map(Number);
                                const [y, m, d] = parts;
                                if (!y || !m || !d || m < 1 || m > 12 || d < 1 || d > 31) {
                                    console.warn(`Invalid date: "${target}"`);
                                    return;
                                }
                                if (y === month.getFullYear() && m - 1 === month.getMonth() && d === month.getDate()) return;
                                month = new Date(y, m - 1, d);
                            } else {
                                const parts = s.split('-').map(Number);
                                const [y, m] = parts;
                                if (!y || !m || m < 1 || m > 12) {
                                    console.warn(`Invalid month: "${target}"`);
                                    return;
                                }
                                if (y === month.getFullYear() && m - 1 === month.getMonth()) return;
                                month = new Date(y, m - 1, 1);
                            }

                            monthlyGraph(chart, optsFn);
                        }
                    },
                    myNext: {
                        title: `Next ${period}`, icon: 'path://M0,0 L15,15 L0,30Z',
                        onclick: () => {
                            month = new Date(month.getFullYear(), month.getMonth() + (is_daily ? 0 : 1), is_daily ? month.getDate() + 1 : 1);
                            monthlyGraph(chart, optsFn)
                        }
                    },
                },
            }, {
                right: 0,
                feature: {
                    dataZoom: { yAxisIndex: "none" },
                    myResetZoom: {
                        title: 'Reset Zoom',
                        icon: 'path://M4,7H7M4,7V4M4,7A8,8 0 1,1 3,14',
                        onclick: () => { chart.dispatchAction({ type: 'dataZoom', startValue: start.getTime(), endValue: end.getTime() }) },
                    },
                    saveAsImage: {},
                }
            }],
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'time', min: start.getTime(), max: end.getTime() },
            yAxis: { type: 'value' },
            ...opts,
        });
    }

    finally {
        // hide loading animation
        chart.hideLoading();
    }
}

