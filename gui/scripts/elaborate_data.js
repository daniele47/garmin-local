export function toSeries(obj, monthDate, transform = null) {
    const y = monthDate.getFullYear()
    const m = monthDate.getMonth()

    const xs = [] // time in unix seconds
    const ys = [] // values

    // filter by month AND convert into arrays uplot can use
    for (const t in obj) {
        const d = new Date(t)
        if (d.getFullYear() === y && d.getMonth() === m) {
            xs.push(d.getTime() / 1000)
            ys.push(transform ? transform(d, obj[t]) : obj[t])
        }
    }

    return [xs, ys]
}

export function toSeriesCumDay(obj, monthDate) {
    let acc = 0
    let lastDay = null

    return toSeries(obj, monthDate, (d, v) => {
        const day = d.getDate()
        if (day !== lastDay) {
            acc = 0
            lastDay = day
        }
        acc += v
        return acc
    })
}

export function toSeriesDense(obj, monthDate, stepMs) {
    const y = monthDate.getFullYear()
    const m = monthDate.getMonth()

    // month range in local time
    const start = new Date(y, m, 1).getTime()
    const end = new Date(y, m + 1, 1).getTime()

    // lookup: ms --> value, only for entries in this month
    const map = new Map()
    for (const t in obj) {
        const ms = new Date(t).getTime()
        if (ms >= start && ms < end) {
            map.set(ms, obj[t])
        }
    }

    // walk every step from start to end, null where missing
    const xs = []
    const ys = []
    for (let ms = start; ms < end; ms += stepMs) {
        xs.push(ms / 1000)
        ys.push(map.has(ms) ? map.get(ms) : null)
    }

    return [xs, ys]
}
