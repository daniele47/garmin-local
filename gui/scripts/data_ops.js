export function filterMonth(data, month) {
    // turn month into string
    if (typeof month === "string") {
        const [y, m] = month.split("_").map(Number);
        month = new Date(y, m - 1, 1);
    }
    const y = month.getFullYear();
    const m = month.getMonth();

    // filter based on month
    return data.filter(([date_str]) => {
        const d = new Date(date_str);
        return d.getFullYear() === y && d.getMonth() === m;
    });
}
