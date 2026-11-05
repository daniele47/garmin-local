import { TabulatorFull as Tabulator } from '../vendor/tabulator/tabulator.esm.min.js';

const tables = [];

export function createTable(dom, options = {}) {
    const table = new Tabulator(dom, options ?? {});
    tables.push(table);
    return table;
}

export function destroyAllTables() {
    while (tables.length) tables.pop().destroy();
}

export function redrawAllTables() {
    for (const table of tables) table.redraw();
}
