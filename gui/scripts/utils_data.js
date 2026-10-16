export function filterByDate(data, start, end) {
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
    return data.slice(Math.max(0, lo - 1), Math.min(data.length, hi + 2));
}

export function accumulateByDay(data) {
    let sum = 0;
    let currentDay = null;
    return data.map(([timestamp, value]) => {
        const date = new Date(timestamp);
        const day = date.toDateString();
        if (day !== currentDay) {
            sum = 0;
            currentDay = day;
        }
        sum += value;
        return [timestamp, sum];
    });
}
