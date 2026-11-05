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
    const fmt_date = `${date.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}`
    const opts = optsFn(await loadMonth(date), (arr, cumDaily, filterOpts = false) => {
        const filtered = filterByDate(arr, start, end, filterOpts)
        return cumDaily ? accumulateByDay(filtered) : filtered
    }, (date) => new Date(Math.max(start.getTime(), Math.min(end.getTime(), new Date(date).getTime()))))


    new Tabulator(tableDom, opts)
}

