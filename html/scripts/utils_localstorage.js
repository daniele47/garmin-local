export class LocalStorage {
    #defaults;

    constructor(options = {}) {
        this.#defaults = {
            prefix: "",
            ...options
        };
    }

    set(name, value) {
        localStorage.setItem(
            this.#defaults.prefix + name,
            JSON.stringify(value)
        );
    }

    get(name) {
        const value = localStorage.getItem(this.#defaults.prefix + name);
        return value === null ? null : JSON.parse(value);
    }

    get_or(name, otherwise) {
        return this.has(name) ? this.get(name) : otherwise;
    }

    has(name) {
        return localStorage.getItem(this.#defaults.prefix + name) !== null;
    }

    delete(name) {
        localStorage.removeItem(this.#defaults.prefix + name);
    }

    clear() {
        const prefix = this.#defaults.prefix;

        if (!prefix) {
            localStorage.clear();
            return;
        }

        for (let i = localStorage.length - 1; i >= 0; i--) {
            const key = localStorage.key(i);
            if (key.startsWith(prefix)) {
                localStorage.removeItem(key);
            }
        }
    }
}

