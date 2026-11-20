import { TabulatorFull as Tabulator } from '../vendor/tabulator/tabulator.esm.min.js';
import { loadMonth } from "./utils_loader.js"
import { filterByDate, accumulateByDay } from "./utils_data.js"
import { globalMonth } from "./utils_time.js"

export async function simpleTable(tableDom, opts) {
    const columns = [
        {
            title: "#",
            formatter: "rownum",
            headerSort: false,
        },
        ...opts.columns,
    ];

    new Tabulator(tableDom, { ...opts, columns });
}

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
    const fmt = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
    const display = d => d.toLocaleString("en-US", { month: "long", year: "numeric" });
    monthInput.placeholder = fmt(new Date());
    monthInput.value = display(date);
    monthInput.addEventListener("focus", () => {
        monthInput.value = fmt(date);
        monthInput.select();
    });
    monthInput.addEventListener("blur", () => {
        monthInput.value = display(date);
    });
    monthInput.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            monthInput.blur();
            return;
        }
        if (e.key !== "Enter") return;
        if (monthInput.value.trim() === "") {
            monthInput.blur();
            tableDom.innerHTML = "";
            monthlyTable(tableDom, optsFn, new Date());
            return;
        }
        const m = monthInput.value.match(/^(\d{4})-(\d{1,2})$/);
        if (!m) {
            monthInput.value = display(date);
            monthInput.blur();
            return;
        }
        const d = new Date(Number(m[1]), Number(m[2]) - 1, 1);
        monthInput.blur();
        tableDom.innerHTML = "";
        monthlyTable(tableDom, optsFn, d);
    });
    const tableContainer = document.createElement("div")
    tableContainer.id = "tableContainer"
    const tableDiv = document.createElement("div");
    tableDiv.id = "tableDiv"
    tableDom.appendChild(toolbar);
    tableDom.appendChild(tableContainer);
    toolbar.appendChild(prev);
    toolbar.appendChild(monthInput);
    toolbar.appendChild(next);
    tableContainer.appendChild(tableDiv)

    simpleTable(tableDiv, opts)
}

