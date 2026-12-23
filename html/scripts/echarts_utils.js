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

export function connectAll(group = 'charts') {
    echarts.connect(group);
}
