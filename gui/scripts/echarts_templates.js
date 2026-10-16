import { loadMonth } from "/scripts/load_files.js"

let month = new Date();

export async function monthlyGraph(chart, optsFn) {
    // show loading animation
    chart.showLoading({
        maskColor: 'rgba(0, 0, 0, 0.25)',
        text: '',
        spinnerRadius: 30,
        lineWidth: 5,
        color: '#fff'
    });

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
                        show: true, title: 'Prev Month', icon: 'path://M15,0 L0,15 L15,30 Z',
                        onclick: () => { month = new Date(month.getFullYear(), month.getMonth() - 1, 1); monthlyGraph(chart, optsFn) }
                    },
                    myNext: {
                        show: true, title: 'Next Month', icon: 'path://M0,0 L15,15 L0,30Z',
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

