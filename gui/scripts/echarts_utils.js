import * as echarts from '/vendor/echarts/echarts.esm.min.js';

export function createGraph(dom) {
    return echarts.init(dom, 'dark');
}
