import { loadMonth } from "./utils_loader.js"
import { showLoading } from "./echarts_utils.js";

let month = new Date();

export async function monthlyGraph(chart, optsFn) {
    // show loading animation
    showLoading(chart)

    try {
        // load monthly data
        const opts = optsFn(await loadMonth(month))
        const start = new Date(month.getFullYear(), month.getMonth(), 1, 0, 0, 0);
        const end = new Date(month.getFullYear(), month.getMonth() + 1, 0, 23, 59, 59);

        // update chart
        chart.setOption({
            animation: false,
            dataZoom: [{ type: 'inside', filterMode: 'none' }],
            legend: {},
            toolbox: {
                feature: {
                    myPrev: {
                        title: 'Prev Month',
                        icon: 'path://M15,0 L0,15 L15,30 Z',
                        onclick: () => { month = new Date(month.getFullYear(), month.getMonth() - 1, 1); monthlyGraph(chart, optsFn) }
                    },
                    myPickMonth: {
                        title: 'Pick Month',
                        icon: 'path://M2,4 L28,4 L28,28 L2,28 Z M2,10 L28,10 M8,2 L8,6 M22,2 L22,6',
                        onclick: () => {
                            const s = prompt('Month (YYYY-MM):', `${month.getFullYear()}-${String(month.getMonth() + 1).padStart(2, '0')}`);
                            if (!s) return;
                            const [y, m] = s.split('-').map(Number);
                            if (!y || !m || m < 1 || m > 12) {
                                console.warn(`Invalid month: "${s}"`);
                                return;
                            }
                            month = new Date(y, m - 1, 1);
                            monthlyGraph(chart, optsFn);
                        }
                    },
                    myNext: {
                        title: 'Next Month', icon: 'path://M0,0 L15,15 L0,30Z',
                        onclick: () => { month = new Date(month.getFullYear(), month.getMonth() + 1, 1); monthlyGraph(chart, optsFn) }
                    },
                    dataZoom: { yAxisIndex: "none" },
                    myResetZoom: {
                        title: 'Reset Zoom',
                        icon: 'path://M4,7H7M4,7V4M4,7A8,8 0 1,1 3,14',
                        onclick: () => { chart.dispatchAction({ type: 'dataZoom', startValue: start.getTime(), endValue: end.getTime() }) },
                    },
                }
            },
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

