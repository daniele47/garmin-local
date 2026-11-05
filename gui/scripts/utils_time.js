export function dateToYearMonth(date) {
    if (date === null) return null
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, "0");
    return `${y}_${m}`;
}

export function yearMonthToDate(str) {
    if (str === null) return null
    const [y, m] = str.split("_").map(Number);
    if (Number.isNaN(y) || Number.isNaN(m)) return null;
    return new Date(y, m - 1, 1);
}

let month = new Date();
export function globalMonth(update = null) {
    if (update != null) month = update;
    return month;
}
