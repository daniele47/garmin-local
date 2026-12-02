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

export function dateFilter(headerValue, cellValue) {
    function toLocalParts(v) {
        let d;
        if (v instanceof Date) d = v;
        else d = new Date(v);
        if (isNaN(d)) return null;
        return { y: d.getFullYear(), mo: d.getMonth() + 1, d: d.getDate() };
    }
    function norm(parts, prec) {
        const pad = (n, w) => String(n).padStart(w, "0");
        if (prec === 1) return `${parts.y}`;
        if (prec === 2) return `${parts.y}/${pad(parts.mo, 2)}`;
        return `${parts.y}/${pad(parts.mo, 2)}/${pad(parts.d, 2)}`;
    }
    function parseHeader(s, strict) {
        s = String(s).trim();
        const re = strict ? /^(\d{4})(?:\/(\d{1,2})(?:\/(\d{1,2}))?)?$/ : /^(\d{4})(?:\/(\d{1,2})(?:\/(\d{1,2}))?)?/;
        const m = re.exec(s);
        if (!m) return null;
        const y = +m[1], mo = m[2] == null ? null : +m[2], d = m[3] == null ? null : +m[3];
        if (mo != null && (mo < 1 || mo > 12)) return null;
        if (d != null && (d < 1 || d > 31)) return null;
        const prec = d != null ? 3 : mo != null ? 2 : 1;
        return { y, mo: mo ?? 1, d: d ?? 1, prec };
    }
    function trunc(normStr, prec) {
        return normStr.split("/").slice(0, prec).join("/");
    }
    headerValue = String(headerValue ?? "").trim();
    if (!headerValue) return true;
    const parts = toLocalParts(cellValue);
    if (!parts) return false;
    const cell = norm(parts, 3);
    if (/^\d{4}(?:\/\d{1,2}(?:\/\d{1,2})?)?$/.test(headerValue)) {
        const h = parseHeader(headerValue, true);
        if (!h) return false;
        return trunc(cell, h.prec) === norm(h, h.prec);
    }
    return headerValue.split("|").some(group => {
        const regex = /(>=|<=|!=|>|<|=)\s*(\d{4}(?:\/\d{1,2}(?:\/\d{1,2})?)?)/g;
        const conditions = [...group.matchAll(regex)];
        if (!conditions.length) return false;
        if (group.replace(regex, "").replace(/\s/g, "")) return false;
        return conditions.every(([, op, value]) => {
            const h = parseHeader(value, true);
            if (!h) return false;
            const a = trunc(cell, h.prec);
            const b = norm(h, h.prec);
            switch (op) {
                case ">": return a > b;
                case ">=": return a >= b;
                case "<": return a < b;
                case "<=": return a <= b;
                case "=": return a === b;
                case "!=": return a !== b;
            }
        });
    });
}

export function durationFilter(headerValue, cellValue) {
    function isDigits(s) {
        if (s.length === 0) return false;
        for (const c of s) if (c < "0" || c > "9") return false;
        return true;
    }
    function parseDuration(value) {
        const str = String(value).trim();
        if (!str) return null;
        if (str.indexOf(":") !== -1) {
            const parts = str.split(":");
            if (parts.length < 1 || parts.length > 3) return null;
            for (const p of parts) if (!isDigits(p)) return null;
            const nums = parts.map(Number);
            for (const n of nums) if (!Number.isSafeInteger(n)) return null;
            if (parts.length >= 2 && nums[nums.length - 1] > 59) return null;
            if (parts.length === 3 && nums[1] > 59) return null;
            if (nums.length === 1) return nums[0];
            if (nums.length === 2) return nums[0] * 60 + nums[1];
            return nums[0] * 3600 + nums[1] * 60 + nums[2];
        }
        let total = 0;
        let i = 0;
        let sawUnit = false;
        while (i < str.length) {
            while (i < str.length && (str[i] === " " || str[i] === "\t")) i++;
            if (i >= str.length) break;
            let start = i;
            while (i < str.length && str[i] >= "0" && str[i] <= "9") i++;
            if (i === start) return null;
            const n = Number(str.slice(start, i));
            if (!Number.isSafeInteger(n)) return null;
            while (i < str.length && (str[i] === " " || str[i] === "\t")) i++;
            if (i >= str.length) return null;
            const u = str[i].toLowerCase();
            if (u !== "h" && u !== "m" && u !== "s") return null;
            i++;
            if (u === "h") total += n * 3600;
            else if (u === "m") total += n * 60;
            else total += n;
            sawUnit = true;
        }
        return sawUnit ? total : null;
    }
    function isBareDuration(value) {
        if (value.indexOf(":") !== -1) {
            const parts = value.split(":");
            if (parts.length < 1 || parts.length > 3) return false;
            for (const p of parts) if (!isDigits(p)) return false;
            return true;
        }
        let i = 0;
        let sawUnit = false;
        while (i < value.length) {
            while (i < value.length && (value[i] === " " || value[i] === "\t")) i++;
            if (i >= value.length) break;
            let start = i;
            while (i < value.length && value[i] >= "0" && value[i] <= "9") i++;
            if (i === start) return false;
            while (i < value.length && (value[i] === " " || value[i] === "\t")) i++;
            if (i >= value.length) return false;
            const u = value[i].toLowerCase();
            if (u !== "h" && u !== "m" && u !== "s") return false;
            i++;
            sawUnit = true;
        }
        return sawUnit;
    }
    function parseConditions(group) {
        const out = [];
        let i = 0;
        while (i < group.length) {
            while (i < group.length && (group[i] === " " || group[i] === "\t")) i++;
            if (i >= group.length) break;
            let op = "";
            if (group[i] === ">" || group[i] === "<" || group[i] === "!" || group[i] === "=") {
                op += group[i];
                i++;
                if (i < group.length && group[i] === "=") {
                    op += "=";
                    i++;
                }
            }
            if (op !== ">" && op !== ">=" && op !== "<" && op !== "<=" && op !== "=" && op !== "!=") return null;
            while (i < group.length && (group[i] === " " || group[i] === "\t")) i++;
            let start = i;
            while (i < group.length) {
                const c = group[i];
                if (c === " " || c === "\t") break;
                if (c === ">" || c === "<" || c === "!" || c === "=") break;
                if ((c >= "0" && c <= "9") || c === ":" || c === "h" || c === "H" || c === "m" || c === "M" || c === "s" || c === "S") {
                    i++;
                    continue;
                }
                return null;
            }
            if (i === start) return null;
            out.push([op, group.slice(start, i)]);
        }
        return out.length ? out : null;
    }
    headerValue = String(headerValue ?? "").trim();
    if (!headerValue) return true;
    const n = parseDuration(cellValue);
    if (n == null) return false;
    if (isBareDuration(headerValue)) {
        const expected = parseDuration(headerValue);
        return expected != null && n === expected;
    }
    return headerValue.split("|").some(group => {
        const conditions = parseConditions(group);
        if (!conditions) return false;
        for (const [op, value] of conditions) {
            const v = parseDuration(value);
            if (v == null) return false;
            if (op === ">" && !(n > v)) return false;
            if (op === ">=" && !(n >= v)) return false;
            if (op === "<" && !(n < v)) return false;
            if (op === "<=" && !(n <= v)) return false;
            if (op === "=" && !(n === v)) return false;
            if (op === "!=" && !(n !== v)) return false;
        }
        return true;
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

