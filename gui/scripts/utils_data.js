export function filterByDate(data, start, end, includeNeighbors = true) {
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
        if (t >= s && t <= e) {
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
    const result = [];
    for (const [timestamp, value] of data) {
        const date = new Date(timestamp);
        const day = date.toDateString();
        if (day !== currentDay) {
            sum = 0;
            currentDay = day;
            // add sentinel 0 value if midnight is missing
            const midnight = new Date(date);
            midnight.setHours(0, 0, 0, 0);
            if (date.getTime() !== midnight.getTime()) {
                result.push([midnight.getTime(), 0]);
            }
        }
        sum += value;
        result.push([timestamp, sum]);
    }
    return result;
}

export function reduceByDay(data, reducer, centerAtNoon = true) {
    const byDay = new Map();
    for (const [timestamp, value] of data) {
        const day = new Date(timestamp).toDateString();
        byDay.set(day, byDay.has(day) ? reducer(byDay.get(day), value) : value);
    }
    return [...byDay.entries()].map(([day, value]) => {
        const d = new Date(day);
        if (centerAtNoon) d.setHours(12, 0, 0, 0);
        return [d.getTime(), value];
    });
}

export function mergeEntries(data1, data2) {
    const merged = [];
    let i = 0;
    let j = 0;
    while (i < data1.length && j < data2.length) {
        const [date1, value1] = data1[i];
        const [date2, value2] = data2[j];

        if (date1 === date2) {
            merged.push([date1, value1 + value2]);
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
