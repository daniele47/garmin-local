export function filterByDate(data, start, end, { includeNeighbors = false, spanLeft = 0, spanRight = 0 }) {
    if (start >= end) {
        throw new Error("start must be < end");
    }
    if (spanLeft < 0 || spanRight < 0){
            throw new Error("spanLeft and spanRight must be positive");
    }
    const s = new Date(start).getTime();
    const e = new Date(end).getTime();
    let lo = -1, hi = -1;
    let prev = -Infinity;
    for (let i = 0; i < data.length; i++) {
        const t = new Date(data[i][0]).getTime();
        // assert array is sorted by time
        if (!(prev < t)) {
            throw new Error(`Data not strictly ordered at index ${i}: ${data[i - 1][0]} >= ${data[i][0]}`);
        }
        prev = t;
        if (s <= t + spanRight && e >= t - spanLeft) {
            if (lo === -1) lo = i;
            hi = i;
        }
    }
    if (lo === -1) return [];
    return data.slice(
        includeNeighbors ? Math.max(0, lo - 1) : lo,
        includeNeighbors ? Math.min(data.length, hi + 2) : hi + 1
    );
}

export function accumulateByDay(data) {
    let sum = 0;
    let currentDay = null;
    let prevMidnight = null;
    const result = [];
    for (const [timestamp, value] of data) {
        const date = new Date(timestamp);
        const day = date.toDateString();
        if (day !== currentDay) {
            const midnight = new Date(date);
            midnight.setHours(0, 0, 0, 0);
            if (prevMidnight !== null) {
                const d = new Date(prevMidnight);
                d.setDate(d.getDate() + 1);
                while (d < midnight) {
                    result.push([new Date(d), 0]);
                    d.setDate(d.getDate() + 1);
                }
            }
            sum = 0;
            currentDay = day;
            prevMidnight = midnight;
            if (date.getTime() !== midnight.getTime()) {
                result.push([midnight, 0]);
            }
        }
        sum += value;
        result.push([date, sum]);
    }
    return result;
}

export function reduceByDay(data, reducer, centerAtNoon = false, def = 0) {
    const byDay = new Map();
    for (const [timestamp, value] of data) {
        const day = new Date(timestamp).toDateString();
        byDay.set(day, byDay.has(day) ? reducer(byDay.get(day), value) : value);
    }
    const days = [...byDay.keys()];
    if (days.length === 0) return [];
    const first = new Date(days[0]);
    const last = new Date(days[days.length - 1]);
    const result = [];
    for (let d = new Date(first); d <= last; d.setDate(d.getDate() + 1)) {
        const key = d.toDateString();
        const value = byDay.has(key) ? byDay.get(key) : def;
        const out = new Date(d);
        if (centerAtNoon) out.setHours(12, 0, 0, 0);
        result.push([out, value]);
    }
    return result;
}

export function reduceByWeek(data, reducer, centerAtThursdayNoon = false, def = 0) {
    const byWeek = new Map();
    for (const [timestamp, value] of data) {
        const week = new Date(timestamp);
        week.setDate(week.getDate() - (week.getDay() + 6) % 7);
        const key = week.toDateString();
        byWeek.set(key, byWeek.has(key) ? reducer(byWeek.get(key), value) : value);
    }
    const weeks = [...byWeek.keys()];
    if (weeks.length === 0) return [];
    const first = new Date(weeks[0]);
    const last = new Date(weeks[weeks.length - 1]);
    const result = [];
    for (let d = new Date(first); d <= last; d.setDate(d.getDate() + 7)) {
        const key = d.toDateString();
        const out = new Date(d);
        if (centerAtThursdayNoon) out.setHours(84, 0, 0, 0);
        result.push([out, byWeek.has(key) ? byWeek.get(key) : def]);
    }
    return result;
}

export function mergeEntries(data1, data2) {
    const merged = [];
    let i = 0;
    let j = 0;
    while (i < data1.length && j < data2.length) {
        const [t1, value1] = data1[i];
        const [t2, value2] = data2[j];
        const date1 = new Date(t1).getTime();
        const date2 = new Date(t2).getTime();

        if (date1 === date2) {
            merged.push([t1, value1 + value2]);
            i++;
            j++;
        } else if (date1 < date2) {
            merged.push(data1[i++]);
        } else {
            merged.push(data2[j++]);
        }
    }
    // Append any remaining entries
    while (i < data1.length) merged.push(data1[i++]);
    while (j < data2.length) merged.push(data2[j++]);
    return merged
}
