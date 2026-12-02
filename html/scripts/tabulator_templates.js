import { TabulatorFull as Tabulator } from '../vendor/tabulator/tabulator.esm.min.js';
import { loadMonth } from "./utils_loader.js"
import { filterByDate, accumulateByDay } from "./utils_data.js"
import { globalMonth, globalDay } from "./utils_time.js"

export function regexFilter(headerValue, cellValue) {
    if (!headerValue) return true;
    if (cellValue == null) return false;

    try {
        return new RegExp(headerValue, "i").test(String(cellValue));
    } catch {
        return false;
    }
};

export function numericFilter(headerValue, cellValue) {
    headerValue = headerValue.trim();
    if (!headerValue) return true;
    const n = Number(cellValue);
    if (!Number.isFinite(n)) return false;
    // A lone number means equality
    if (/^-?\d+(?:\.\d+)?$/.test(headerValue)) {
        return n === Number(headerValue);
    }
    return headerValue.split("|").some(group => {
        const conditions = [
            ...group.matchAll(
                /(>=|<=|!=|>|<|=)\s*(-?\d+(?:\.\d+)?)/g
            )
        ];
        if (!conditions.length) return false;
        // Ensure every character was consumed
        const remainder = group.replace(
            /(>=|<=|!=|>|<|=)\s*(-?\d+(?:\.\d+)?)/g,
            ""
        ).replace(/\s/g, "");
        if (remainder) return false;
        return conditions.every(([, op, value]) => {
            const v = Number(value);
            switch (op) {
                case ">": return n > v;
                case ">=": return n >= v;
                case "<": return n < v;
                case "<=": return n <= v;
                case "=": return n === v;
                case "!=": return n !== v;
            }
        });
    });
};

export function durationFilter(headerValue, cellValue) {
    function parseDuration(value) {
        const parts = String(value).trim().split(":");
        if (parts.length < 1 || parts.length > 3) return null;
        if (!parts.every(p => /^\d+$/.test(p))) return null;
        const nums = parts.map(Number);
        if (nums.some(n => !Number.isSafeInteger(n))) return null;
        if (parts.length >= 2 && nums.at(-1) > 59) return null;
        if (parts.length === 3 && nums[1] > 59) return null;
        switch (nums.length) {
            case 1: return nums[0];
            case 2: return nums[0] * 60 + nums[1];
            case 3: return nums[0] * 3600 + nums[1] * 60 + nums[2];
        }
    }
    headerValue = String(headerValue ?? "").trim();
    if (!headerValue) return true;
    const n = parseDuration(cellValue);
    if (n == null) return false;
    // Bare duration means equality
    if (/^\d+(?::\d{1,2}){0,2}$/.test(headerValue)) {
        const expected = parseDuration(headerValue);
        return expected != null && n === expected;
    }
    return headerValue.split("|").some(group => {
        const regex = /(>=|<=|!=|>|<|=)\s*(\d+(?::\d{1,2}){0,2})/g;
        const conditions = [...group.matchAll(regex)];
        if (!conditions.length) return false;
        // Reject unparsed characters
        const remainder = group.replace(regex, "").replace(/\s/g, "");
        if (remainder) return false;
        return conditions.every(([, op, value]) => {
            const v = parseDuration(value);
            if (v == null) return false;
            switch (op) {
                case ">": return n > v;
                case ">=": return n >= v;
                case "<": return n < v;
                case "<=": return n <= v;
                case "=": return n === v;
                case "!=": return n !== v;
            }
        });
    });
}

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
    const display = d => d.toLocaleString("en-GB", { month: "long", year: "numeric" });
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

export async function dailyTable(tableDom, optsFn, date = null) {
    // default date to current date
    date = globalDay(date)

    // load monthly data
    const start = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 0, 0, 0)
    const end = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 23, 59, 59)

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
        const d = new Date(date.getFullYear(), date.getMonth(), date.getDate() - 1);
        tableDom.innerHTML = "";
        dailyTable(tableDom, optsFn, d);
    });

    const next = document.createElement("div");
    next.id = "gotonext"
    next.addEventListener("click", () => {
        const d = new Date(date.getFullYear(), date.getMonth(), date.getDate() + 1);
        tableDom.innerHTML = "";
        dailyTable(tableDom, optsFn, d);
    });

    const dateInput = document.createElement("input");
    dateInput.id = "setmonth";
    dateInput.type = "text";

    const fmt = d => [
        d.getFullYear(),
        String(d.getMonth() + 1).padStart(2, "0"),
        String(d.getDate()).padStart(2, "0")
    ].join("-");

    const display = d => d.toLocaleDateString("en-GB", {
        weekday: "short",
        day: "numeric",
        month: "long",
        year: "numeric"
    });

    dateInput.placeholder = fmt(new Date());
    dateInput.value = display(date);

    dateInput.addEventListener("focus", () => {
        dateInput.value = fmt(date);
        dateInput.select();
    });

    dateInput.addEventListener("blur", () => {
        dateInput.value = display(date);
    });

    dateInput.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            dateInput.blur();
            return;
        }
        if (e.key !== "Enter") return;

        if (dateInput.value.trim() === "") {
            dateInput.blur();
            tableDom.innerHTML = "";
            dailyTable(tableDom, optsFn, new Date());
            return;
        }

        const m = dateInput.value.match(/^(\d{4})-(\d{2})-(\d{2})$/);
        if (!m) {
            dateInput.value = display(date);
            dateInput.blur();
            return;
        }

        const [, y, mo, day] = m;
        const d = new Date(Number(y), Number(mo) - 1, Number(day));

        // validate actual calendar date
        if (
            d.getFullYear() !== Number(y) ||
            d.getMonth() !== Number(mo) - 1 ||
            d.getDate() !== Number(day)
        ) {
            dateInput.value = display(date);
            dateInput.blur();
            return;
        }

        dateInput.blur();
        tableDom.innerHTML = "";
        dailyTable(tableDom, optsFn, d);
    });

    const tableContainer = document.createElement("div")
    tableContainer.id = "tableContainer"

    const tableDiv = document.createElement("div");
    tableDiv.id = "tableDiv"

    tableDom.appendChild(toolbar);
    tableDom.appendChild(tableContainer);

    toolbar.appendChild(prev);
    toolbar.appendChild(dateInput);
    toolbar.appendChild(next);

    tableContainer.appendChild(tableDiv)

    simpleTable(tableDiv, opts)
}

