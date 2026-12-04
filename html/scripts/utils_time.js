import { LocalStorage } from "./utils_localstorage.js";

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

export function dateToYearMonthDay(date) {
    const d = new Date(date)
    return `${d.getFullYear()}/${String(d.getMonth() + 1).padStart(2, "0")}/${String(d.getDate()).padStart(2, "0")}`;
}

export function dateToHourMinuteSecond(date) {
    const d = new Date(date);
    return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}:${String(d.getSeconds()).padStart(2, "0")}`;
}

export function secondsToHourMinuteSecond(seconds) {
    if (Number.isNaN(seconds)) { return "-" }
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    seconds = seconds % 60;
    return [
        String(hours).padStart(2, "0"),
        String(minutes).padStart(2, "0"),
        String(seconds).padStart(2, "0")
    ].join(":");
}

let month = null;
export function globalMonth(update = null) {
    const locstorage = new LocalStorage()
    const locstorage_name = "global_month"
    month = update ? update : (month ? month : locstorage.get_or(locstorage_name, new Date()))
    locstorage.set(locstorage_name, month)
    month = new Date(month)
    return month;
}

let wday = new Date();
export function globalWday(update = null) {
    const locstorage = new LocalStorage()
    const locstorage_name = "global_wday"
    wday = update ? update : (wday ? wday : locstorage.get_or(locstorage_name, new Date()))
    locstorage.set(locstorage_name, wday)
    wday = new Date(wday)
    return wday;
}

let day = new Date();
export function globalDay(update = null) {
    const locstorage = new LocalStorage()
    const locstorage_name = "global_day"
    day = update ? update : (day ? day : locstorage.get_or(locstorage_name, new Date()))
    locstorage.set(locstorage_name, day)
    day = new Date(day)
    return day;
}
