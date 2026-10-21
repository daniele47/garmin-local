import * as echarts from '../vendor/echarts/echarts.esm.min.js';

const graphs = [];

export function createGraph(dom) {
    const chart = echarts.init(dom, 'dark');
    graphs.push(chart);
    return chart;
}

export function destroyAllGraphs() {
    while (graphs.length) graphs.pop().dispose();
}

export function resizeAll() {
    for (const chart of graphs) chart.resize()
}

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
        type: 'custom',
        label: {
            show: true,
            position: "top",
            color: "#ccc"
        },
        tooltip: { trigger: 'none', },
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
