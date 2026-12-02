export class Cookie {
    #defaults;

    constructor(options = {}) {
        this.#defaults = {
            days: 30,
            path: "/",
            sameSite: "Lax",
            secure: false,
            ...options
        };
    }

    set(name, value, options = {}) {
        const opts = { ...this.#defaults, ...options };
        const encoded = encodeURIComponent(JSON.stringify(value));
        const parts = [
            `${encodeURIComponent(name)}=${encoded}`,
            `path=${opts.path}`,
            `SameSite=${opts.sameSite}`
        ];
        if (opts.days !== null) {
            const expires = new Date(Date.now() + opts.days * 864e5).toUTCString();
            parts.push(`expires=${expires}`);
        }
        if (opts.secure) parts.push("Secure");
        document.cookie = parts.join("; ");
    }

    get(name) {
        const key = `${encodeURIComponent(name)}=`;
        const cookie = document.cookie
            .split("; ")
            .find(c => c.startsWith(key));
        return JSON.parse(decodeURIComponent(cookie.slice(key.length)));
    }

    get_or(name, otherwise) {
        return this.has(name) ? this.get(name) : otherwise
    }

    has(name) {
        const key = `${encodeURIComponent(name)}=`;
        return document.cookie.split("; ").some(c => c.startsWith(key));
    }

    delete(name) {
        document.cookie = [
            `${encodeURIComponent(name)}=`,
            "max-age=0",
            `path=${this.#defaults.path}`,
            `SameSite=${this.#defaults.sameSite}`
        ].join("; ");
    }

    clear() {
        for (const cookie of document.cookie.split("; ")) {
            const name = decodeURIComponent(cookie.split("=")[0]);
            this.delete(name);
        }
    }
}
