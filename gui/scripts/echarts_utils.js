import * as echarts from '../vendor/echarts/echarts.esm.min.js';

const graphs = [];

export function createGraph(dom) {
    const chart = echarts.init(dom, 'dark');
    graphs.push(chart);
    return chart;
}

export function destroyAllGraphs() {
    while (graphs.length) graphs.pop().dispose();
    graphs.clear();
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
