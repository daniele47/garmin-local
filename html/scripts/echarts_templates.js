import { loadMonth } from "./utils_loader.js"
import { filterByDate, accumulateByDay } from "./utils_data.js"
import { globalDay, globalMonth } from "./utils_time.js"
import { Cookie } from "./utils_cookie.js";

export function showLoading(chart) {
    chart.showLoading({
        maskColor: 'rgba(0, 0, 0, 0.25)',
        text: '',
        spinnerRadius: 30,
        lineWidth: 5,
        color: '#fff'
    });
}

export function generateCustomAreaOpts(
    clampDateFn,
    timeRange = 1000 * 60 * 60 * 24
) {
    return {
        type: 'custom',
        clip: false,
        label: { show: true, position: "top", color: "#ccc" },
        tooltip: { trigger: 'none' },
        renderItem: (params, api) => {
            const startDate = new Date(api.value(0));
            let endDate;
            if (timeRange === "toNext") {
                const nextValue = api.value(0, params.dataIndexInside + 1);
                endDate = nextValue != null
                    ? new Date(nextValue)
                    : startDate;
            } else {
                endDate = new Date(startDate.getTime() + timeRange);
            }
            const clampedStart = clampDateFn(startDate);
            const clampedEnd = clampDateFn(endDate);
            const value = api.value(1);
            const start = api.coord([clampedStart, value]);
            const end = api.coord([clampedEnd, value]);
            const zero = api.coord([clampedStart, 0]);
            // Manually handle horizontal clipping
            const { x, width } = params.coordSys;
            const left = Math.max(start[0], x);
            const right = Math.min(end[0], x + width);
            if (right <= left) {
                return null;
            }
            return {
                type: 'rect',
                shape: {
                    x: left,
                    y: start[1],
                    width: right - left,
                    height: zero[1] - start[1]
                },
                style: api.style()
            };
        }
    };
}

let monthly_legends = null
const monthly_defaults = { days: false }
export async function monthlyGraph(chart, optsFn, date = null) {
    // show loading animation
    showLoading(chart)

    try {
        // default date to current date
        date = globalMonth(date)

        // load monthly data
        const start = new Date(date.getFullYear(), date.getMonth(), 1, 0, 0, 0)
        const end = new Date(date.getFullYear(), date.getMonth() + 1, 0, 23, 59, 59)
        const fmt_date = `${date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}`
        const opts = optsFn(await loadMonth(date), (arr, cumDaily, filterOpts = false) => {
            const filtered = filterByDate(arr, start, end, filterOpts)
            return cumDaily ? accumulateByDay(filtered) : filtered
        }, (date) => new Date(Math.max(start.getTime(), Math.min(end.getTime(), new Date(date).getTime()))))

        // tweaks on input data
        const days = [];
        const mondays = [];
        const d = new Date(start);
        while (d <= end) {
            if (d.getDay() === 1) mondays.push(d.getTime());
            days.push(d.getTime());
            d.setDate(d.getDate() + 1);
        }
        opts.series ??= [];
        opts.series.push(
            {
                type: 'scatter', data: [], silent: true, name: "days", color: ["#5ab0e0"],
                markLine: {
                    symbol: 'circle', label: { show: false },
                    lineStyle: { width: 2, type: 'solid', opacity: 0.45 },
                    data: days.map(t => ({ xAxis: t })),
                },
            },
            {
                type: 'scatter', data: [], silent: true, name: "weeks", color: ["#a5d0ea"],
                markLine: {
                    symbol: 'diamond', label: { show: false },
                    lineStyle: { width: 2, type: 'solid', opacity: 0.9 },
                    data: mondays.map(t => ({ xAxis: t })),
                },
            },
        );

        chart.actions = {
            prev: () => monthlyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth() - 1, 1)),
            next: () => monthlyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth() + 1, 1)),
            today: () => monthlyGraph(chart, optsFn, new Date()),
            restore: () => chart.dispatchAction({ type: "restore" }),
            toggle_filter: () => {
                const currentZoom = chart.getOption().dataZoom?.[0];
                const isFilter = currentZoom?.filterMode === 'filter';
                const newMode = isFilter ? 'none' : 'filter';
                chart.setOption({
                    toolbox: [{ feature: { myFilterMode: { iconStyle: { opacity: newMode === 'filter' ? 0.5 : 1 } } } }],
                    dataZoom: [{ type: 'inside', filterMode: newMode, ...(currentZoom?.start != null ? { start: currentZoom.start, end: currentZoom.end } : {}) }],
                });
            },
            pick: () => {
                const currentStr = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
                const now = new Date()
                const nowStr = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;

                // build overlay
                const overlay = document.createElement('div');
                overlay.className = 'gprompt-overlay';
                const box = document.createElement('div');
                box.className = 'gprompt';
                const label = document.createElement('div');
                label.className = 'gprompt-label';
                label.textContent = 'Month (YYYY-MM)';
                const input = document.createElement('input');
                input.type = 'text';
                input.className = 'gprompt-input';
                input.value = currentStr;
                input.placeholder = `${nowStr}`;
                const row = document.createElement('div');
                row.className = 'gprompt-row';
                const ok = document.createElement('button');
                ok.className = 'gprompt-btn gprompt-ok';
                ok.textContent = 'OK';
                const cancel = document.createElement('button');
                cancel.className = 'gprompt-btn';
                cancel.textContent = 'Cancel';
                row.append(ok, cancel);
                const err = document.createElement('div');
                err.className = 'gprompt-err';
                box.append(label, input, err, row);
                overlay.append(box);
                document.body.append(overlay);

                let done = false;
                function cleanup() {
                    if (done) return;
                    done = true;
                    document.removeEventListener('keydown', onKey, true);
                    overlay.remove();
                }

                function onKey(e) {
                    if (e.key === 'Escape') { e.stopPropagation(); cleanup(); }
                    if (e.key === 'Enter') { e.stopPropagation(); submit(); }
                }

                function submit() {
                    const s = input.value;
                    if (s === null) return;
                    let newDate;
                    if (s == "") {
                        newDate = now;
                    } else {
                        const parts = s.split('-').map(Number);
                        const [y, m] = parts;
                        if (!y || !m || m < 1 || m > 12) {
                            err.textContent = `Invalid month: "${s}"`;
                            return;
                        }
                        newDate = new Date(y, m - 1, 1);
                    }
                    if (newDate.getFullYear() === date.getFullYear() && newDate.getMonth() === date.getMonth()) {
                        cleanup();
                        return;
                    }
                    cleanup();

                    monthlyGraph(chart, optsFn, newDate);
                }

                ok.onclick = submit;
                cancel.onclick = cleanup;
                overlay.onclick = (e) => { if (e.target === overlay) cleanup(); };
                document.addEventListener('keydown', onKey, true);
                input.focus();
                input.select();
            }
        },

            // update chart
            chart.setOption({
                animation: false,
                dataZoom: [{ type: 'inside', filterMode: 'none' }],
                legend: { selected: { days: false }, },
                title: { text: `${fmt_date}` },
                toolbox: [{
                    right: 0,
                    feature: {
                        restore: {},
                        myFilterMode: { title: 'Toggle filter', icon: 'path://M2,6 L22,6 L14,15 L14,24 L10,21 L10,15 Z', onclick: chart.actions.toggle_filter },
                        saveAsImage: {},
                    }
                },
                {
                    left: 0,
                    feature: {
                        myPrev: { title: 'Prev month', icon: 'path://M15,0 L0,15 L15,30 Z', onclick: chart.actions.prev },
                        myPickDate: { show: true, title: `Pick Month`, icon: 'path://M2,4 L28,4 L28,28 L2,28 Z M2,10 L28,10 M8,2 L8,6 M22,2 L22,6', onclick: chart.actions.pick },
                        myNext: { title: 'Next month', icon: 'path://M0,0 L15,15 L0,30Z', onclick: chart.actions.next },
                    },
                },
                ],
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'time', min: start.getTime(), max: end.getTime(), splitLine: { show: true } },
                yAxis: { type: 'value' },
                ...opts,
            }, { notMerge: true });
    }

    finally {
        // set legends
        const cookie = new Cookie()
        const cookie_name = "monthly_legends"
        monthly_legends ??= cookie.get_or(cookie_name, { ...monthly_defaults })
        cookie.set(cookie_name, monthly_legends)
        chart.setOption({ legend: { selected: monthly_legends } })
        chart.off()
        chart.on("legendselectchanged", (e) => {
            monthly_legends = { ...monthly_legends, ...e.selected }
            cookie.set(cookie_name, monthly_legends)
        })
        chart.on("restore", (_) => {
            monthly_legends = { ...monthly_defaults }
            weekly_legends = { ...weekly_defaults }
            daily_legends = { ...daily_defaults }
            cookie.set(cookie_name, monthly_legends)
        })

        // hide loading animation
        chart.hideLoading();
    }
}


let weekly_legends = null
let weekly_defaults = {}
export async function weeklyGraph(chart, optsFn, date = null) {
    // show loading animation
    showLoading(chart)

    try {
        // normalize date to Monday of the selected week
        date = new Date(globalDay(date))
        date.setDate(date.getDate() - ((date.getDay() + 6) % 7))
        date.setHours(0, 0, 0, 0)

        // calculate week boundaries (Monday - Sunday)
        const start = new Date(date)
        const end = new Date(date)
        end.setDate(end.getDate() + 6)
        end.setHours(23, 59, 59)

        const fmt_date = `${start.toLocaleDateString('en-GB', {
            day: 'numeric',
            month: 'long',
            year: 'numeric'
        })} – ${end.toLocaleDateString('en-GB', {
            day: 'numeric',
            month: 'long',
            year: 'numeric'
        })}`

        // load monthly data and process the entire week
        const opts = optsFn(await loadMonth(date), (arr, cumDaily, filterOpts = false) => {
            const filtered = filterByDate(arr, start, end, filterOpts)
            return cumDaily ? accumulateByDay(filtered) : filtered
        }, (date) => new Date(Math.max(start.getTime(), Math.min(end.getTime(), new Date(date).getTime()))))

        // tweaks on input data
        const days = [];
        const d = new Date(start);
        while (d <= end) {
            days.push(d.getTime());
            d.setDate(d.getDate() + 1);
        }
        opts.series ??= [];
        opts.series.push(
            {
                type: 'scatter', data: [], silent: true, name: "days", color: ["#5ab0e0"],
                markLine: {
                    symbol: 'circle', label: { show: false },
                    lineStyle: { width: 2, type: 'solid', opacity: 0.45 },
                    data: days.map(t => ({ xAxis: t })),
                },
            }
        );

        chart.actions = {
            prev: () => weeklyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth(), date.getDate() - 7)),
            next: () => weeklyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth(), date.getDate() + 7)),
            today: () => weeklyGraph(chart, optsFn, new Date()),
            restore: () => chart.dispatchAction({ type: "restore" }),
            toggle_filter: () => {
                const currentZoom = chart.getOption().dataZoom?.[0];
                const isFilter = currentZoom?.filterMode === 'filter';
                const newMode = isFilter ? 'none' : 'filter';
                chart.setOption({
                    toolbox: [{ feature: { myFilterMode: { iconStyle: { opacity: newMode === 'filter' ? 0.5 : 1 } } } }],
                    dataZoom: [{ type: 'inside', filterMode: newMode, ...(currentZoom?.start != null ? { start: currentZoom.start, end: currentZoom.end } : {}) }],
                });
            },
            pick: () => {
                const currentStr = [
                    date.getFullYear(),
                    String(date.getMonth() + 1).padStart(2, '0'),
                    String(date.getDate()).padStart(2, '0')
                ].join('-');

                const now = new Date()
                const nowStr = [
                    now.getFullYear(),
                    String(now.getMonth() + 1).padStart(2, '0'),
                    String(now.getDate()).padStart(2, '0')
                ].join('-');

                // build overlay
                const overlay = document.createElement('div');
                overlay.className = 'gprompt-overlay';
                const box = document.createElement('div');
                box.className = 'gprompt';
                const label = document.createElement('div');
                label.className = 'gprompt-label';
                label.textContent = 'Week containing date (YYYY-MM-DD)';
                const input = document.createElement('input');
                input.type = 'text';
                input.className = 'gprompt-input';
                input.value = currentStr;
                input.placeholder = nowStr;

                const row = document.createElement('div');
                row.className = 'gprompt-row';
                const ok = document.createElement('button');
                ok.className = 'gprompt-btn gprompt-ok';
                ok.textContent = 'OK';
                const cancel = document.createElement('button');
                cancel.className = 'gprompt-btn';
                cancel.textContent = 'Cancel';
                row.append(ok, cancel);

                const err = document.createElement('div');
                err.className = 'gprompt-err';
                box.append(label, input, err, row);
                overlay.append(box);
                document.body.append(overlay);

                let done = false;

                function cleanup() {
                    if (done) return;
                    done = true;
                    document.removeEventListener('keydown', onKey, true);
                    overlay.remove();
                }

                function onKey(e) {
                    if (e.key === 'Escape') {
                        e.stopPropagation();
                        cleanup();
                    }
                    if (e.key === 'Enter') {
                        e.stopPropagation();
                        submit();
                    }
                }

                function submit() {
                    const s = input.value.trim();
                    let newDate;

                    if (s === '') {
                        newDate = now;
                    } else {
                        const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
                        if (!match) {
                            err.textContent = `Invalid date: "${s}"`;
                            return;
                        }

                        const [, y, m, d] = match;
                        newDate = new Date(Number(y), Number(m) - 1, Number(d));

                        // validate actual calendar date
                        if (
                            newDate.getFullYear() !== Number(y) ||
                            newDate.getMonth() !== Number(m) - 1 ||
                            newDate.getDate() !== Number(d)
                        ) {
                            err.textContent = `Invalid date: "${s}"`;
                            return;
                        }
                    }

                    // normalize selected date to Monday
                    newDate.setDate(newDate.getDate() - ((newDate.getDay() + 6) % 7));

                    if (newDate.getTime() === date.getTime()) {
                        cleanup();
                        return;
                    }

                    cleanup();
                    weeklyGraph(chart, optsFn, newDate);
                }

                ok.onclick = submit;
                cancel.onclick = cleanup;
                overlay.onclick = (e) => { if (e.target === overlay) cleanup(); };
                document.addEventListener('keydown', onKey, true);
                input.focus();
                input.select();
            }
        };

        // update chart
        chart.setOption({
            animation: false,
            dataZoom: [{ type: 'inside', filterMode: 'none' }],
            legend: { selected: {} },
            title: { text: fmt_date },
            toolbox: [{
                right: 0,
                feature: {
                    restore: {},
                    myFilterMode: { title: 'Toggle filter', icon: 'path://M2,6 L22,6 L14,15 L14,24 L10,21 L10,15 Z', onclick: chart.actions.toggle_filter },
                    saveAsImage: {},
                }
            },
            {
                left: 0,
                feature: {
                    myPrev: { title: 'Prev week', icon: 'path://M15,0 L0,15 L15,30 Z', onclick: chart.actions.prev },
                    myPickDate: { show: true, title: 'Pick Week', icon: 'path://M2,4 L28,4 L28,28 L2,28 Z M2,10 L28,10 M8,2 L8,6 M22,2 L22,6', onclick: chart.actions.pick },
                    myNext: { title: 'Next week', icon: 'path://M0,0 L15,15 L0,30Z', onclick: chart.actions.next }
                },
            }],
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'time', min: start.getTime(), max: end.getTime(), splitLine: { show: true } },
            yAxis: { type: 'value' },
            ...opts,
        }, { notMerge: true });
    }

    finally {
        // set legends
        const cookie = new Cookie()
        const cookie_name = "weekly_legends"
        weekly_legends ??= cookie.get_or(cookie_name, { ...weekly_defaults })
        cookie.set(cookie_name, weekly_legends)
        chart.setOption({ legend: { selected: weekly_legends } })
        chart.off()
        chart.on("legendselectchanged", (e) => {
            weekly_legends = { ...weekly_legends, ...e.selected }
            cookie.set(cookie_name, weekly_legends)
        })
        chart.on("restore", (_) => {
            monthly_legends = { ...monthly_defaults }
            weekly_legends = { ...weekly_defaults }
            daily_legends = { ...daily_defaults }
            cookie.set(cookie_name, weekly_legends)
        })

        // hide loading animation
        chart.hideLoading();
    }
}


let daily_legends = null
let daily_defaults = {}
export async function dailyGraph(chart, optsFn, date = null) {
    // show loading animation
    showLoading(chart)

    try {
        // default date to current date
        date = globalDay(date)

        // load monthly data
        const start = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 0, 0, 0)
        const end = new Date(date.getFullYear(), date.getMonth(), date.getDate(), 23, 59, 59)

        const fmt_date = date.toLocaleDateString('en-GB', {
            weekday: 'long',
            day: 'numeric',
            month: 'long',
            year: 'numeric'
        })

        const opts = optsFn(await loadMonth(date), (arr, cumDaily, filterOpts = false) => {
            const filtered = filterByDate(arr, start, end, filterOpts)
            return cumDaily ? accumulateByDay(filtered) : filtered
        }, (date) => new Date(Math.max(start.getTime(), Math.min(end.getTime(), new Date(date).getTime()))))

        chart.actions = {
            prev: () => dailyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth(), date.getDate() - 1)),
            next: () => dailyGraph(chart, optsFn, new Date(date.getFullYear(), date.getMonth(), date.getDate() + 1)),
            today: () => dailyGraph(chart, optsFn, new Date()),
            restore: () => chart.dispatchAction({ type: "restore" }),
            toggle_filter: () => {
                const currentZoom = chart.getOption().dataZoom?.[0];
                const isFilter = currentZoom?.filterMode === 'filter';
                const newMode = isFilter ? 'none' : 'filter';
                chart.setOption({
                    toolbox: [{ feature: { myFilterMode: { iconStyle: { opacity: newMode === 'filter' ? 0.5 : 1 } } } }],
                    dataZoom: [{ type: 'inside', filterMode: newMode, ...(currentZoom?.start != null ? { start: currentZoom.start, end: currentZoom.end } : {}) }],
                });
            },
            pick: () => {
                const currentStr = [
                    date.getFullYear(),
                    String(date.getMonth() + 1).padStart(2, '0'),
                    String(date.getDate()).padStart(2, '0')
                ].join('-');

                const now = new Date()
                const nowStr = [
                    now.getFullYear(),
                    String(now.getMonth() + 1).padStart(2, '0'),
                    String(now.getDate()).padStart(2, '0')
                ].join('-');

                // build overlay
                const overlay = document.createElement('div');
                overlay.className = 'gprompt-overlay';
                const box = document.createElement('div');
                box.className = 'gprompt';
                const label = document.createElement('div');
                label.className = 'gprompt-label';
                label.textContent = 'Date (YYYY-MM-DD)';
                const input = document.createElement('input');
                input.type = 'text';
                input.className = 'gprompt-input';
                input.value = currentStr;
                input.placeholder = nowStr;

                const row = document.createElement('div');
                row.className = 'gprompt-row';
                const ok = document.createElement('button');
                ok.className = 'gprompt-btn gprompt-ok';
                ok.textContent = 'OK';
                const cancel = document.createElement('button');
                cancel.className = 'gprompt-btn';
                cancel.textContent = 'Cancel';
                row.append(ok, cancel);

                const err = document.createElement('div');
                err.className = 'gprompt-err';
                box.append(label, input, err, row);
                overlay.append(box);
                document.body.append(overlay);

                let done = false;

                function cleanup() {
                    if (done) return;
                    done = true;
                    document.removeEventListener('keydown', onKey, true);
                    overlay.remove();
                }

                function onKey(e) {
                    if (e.key === 'Escape') {
                        e.stopPropagation();
                        cleanup();
                    }
                    if (e.key === 'Enter') {
                        e.stopPropagation();
                        submit();
                    }
                }

                function submit() {
                    const s = input.value.trim();
                    let newDate;
                    if (s === '') {
                        newDate = now;
                    } else {
                        const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
                        if (!match) {
                            err.textContent = `Invalid date: "${s}"`;
                            return;
                        }
                        const [, y, m, d] = match;
                        newDate = new Date(Number(y), Number(m) - 1, Number(d));
                        // validate actual calendar date
                        if (newDate.getFullYear() !== Number(y) || newDate.getMonth() !== Number(m) - 1 || newDate.getDate() !== Number(d)) {
                            err.textContent = `Invalid date: "${s}"`;
                            return;
                        }
                    }

                    if (newDate.getFullYear() === date.getFullYear() && newDate.getMonth() === date.getMonth() && newDate.getDate() === date.getDate()) {
                        cleanup();
                        return;
                    }
                    cleanup();
                    dailyGraph(chart, optsFn, newDate);
                }

                ok.onclick = submit;
                cancel.onclick = cleanup;
                overlay.onclick = (e) => { if (e.target === overlay) cleanup(); };
                document.addEventListener('keydown', onKey, true);
                input.focus();
                input.select();
            }
        },

            // update chart
            chart.setOption({
                animation: false,
                dataZoom: [{ type: 'inside', filterMode: 'none' }],
                legend: { selected: {}, },
                title: { text: `${fmt_date}` },
                toolbox: [{
                    right: 0,
                    feature: {
                        restore: {},
                        myFilterMode: { title: 'Toggle filter', icon: 'path://M2,6 L22,6 L14,15 L14,24 L10,21 L10,15 Z', onclick: chart.actions.toggle_filter },
                        saveAsImage: {},
                    }
                },
                {
                    left: 0,
                    feature: {
                        myPrev: { title: 'Prev day', icon: 'path://M15,0 L0,15 L15,30 Z', onclick: chart.actions.prev },
                        myPickDate: { show: true, title: 'Pick Date', icon: 'path://M2,4 L28,4 L28,28 L2,28 Z M2,10 L28,10 M8,2 L8,6 M22,2 L22,6', onclick: chart.actions.pick },
                        myNext: { title: 'Next day', icon: 'path://M0,0 L15,15 L0,30Z', onclick: chart.actions.next }
                    },
                }],
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'time', min: start.getTime(), max: end.getTime(), splitLine: { show: true } },
                yAxis: { type: 'value' },
                ...opts,
            }, { notMerge: true });
    }

    finally {
        // set legends
        const cookie = new Cookie()
        const cookie_name = "daily_legends"
        daily_legends ??= cookie.get_or(cookie_name, { ...daily_defaults })
        cookie.set(cookie_name, daily_legends)
        chart.setOption({ legend: { selected: daily_legends } })
        chart.off()
        chart.on("legendselectchanged", (e) => {
            daily_legends = { ...daily_legends, ...e.selected }
            cookie.set(cookie_name, daily_legends)
        })
        chart.on("restore", (_) => {
            monthly_legends = { ...monthly_defaults }
            weekly_legends = { ...weekly_defaults }
            daily_legends = { ...daily_defaults }
            cookie.set(cookie_name, daily_legends)
        })

        // hide loading animation
        chart.hideLoading();
    }
}

