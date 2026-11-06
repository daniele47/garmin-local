import { TabulatorFull as Tabulator } from '../vendor/tabulator/tabulator.esm.min.js';
import { loadMonth } from "./utils_loader.js"
import { filterByDate, accumulateByDay } from "./utils_data.js"
import { globalMonth } from "./utils_time.js"

export async function monthlyTable(tableDom, optsFn, date = null) {
    // default date to current date
    date = globalMonth(date)

    // load monthly data
    const start = new Date(date.getFullYear(), date.getMonth(), 1, 0, 0, 0)
    const end = new Date(date.getFullYear(), date.getMonth() + 1, 0, 23, 59, 59)
    const opts = optsFn(await loadMonth(date), (arr, cumDaily, filterOpts = false) => {
        const filtered = filterByDate(arr, start, end, filterOpts)
        return cumDaily ? accumulateByDay(filtered) : filtered
    }, (date) => new Date(Math.max(start.getTime(), Math.min(end.getTime(), new Date(date).getTime()))))


    // add toolbar
    const toolbar = document.createElement("div");
    toolbar.id = "toolbar"
    const prev = document.createElement("div");
    prev.id = "gotoprev"
    prev.addEventListener("click", () => {
        const d = new Date(date.getFullYear(), date.getMonth() - 1, 1);
        tableDom.innerHTML = "";
        monthlyTable(tableDom, optsFn, d);
    });
    const next = document.createElement("div");
    next.id = "gotonext"
    next.addEventListener("click", () => {
        const d = new Date(date.getFullYear(), date.getMonth() + 1, 1);
        tableDom.innerHTML = "";
        monthlyTable(tableDom, optsFn, d);
    });
    const monthInput = document.createElement("input");
    monthInput.id = "setmonth";
    monthInput.type = "text";
    monthInput.placeholder = "YYYY-MM";
    monthInput.value = date.toLocaleString("en-US", { month: "long", year: "numeric" });
    const tableDiv = document.createElement("div");
    tableDom.appendChild(toolbar);
    tableDom.appendChild(tableDiv);
    toolbar.appendChild(prev);
    toolbar.appendChild(monthInput);
    toolbar.appendChild(next);

    new Tabulator(tableDiv, opts)
}

