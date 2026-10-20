// customize categories
const FRAGMENT_SEP = '@'
const DEFAULTS = { cat: "health", sub: null }
const CATEGORIES = {
    "health": ["heart-rate", "stress", "respiration"],
    "movement": ["steps", "floors", "intensity-minutes", "calories", "altitude"],
}
const NAMES = {
    "health": "Health", "movement": "Movement", "heart-rate": "Heart rate", "stress": "Stress",
    "respiration": "Respiration", "steps": "Steps", "floors": "Floors",
    "intensity-minutes": "Intensity minutes", "calories": "Calories", "altitude": "Altitude",
};

// utility methods
function renderBars(cat, sub) {
    let [catBar, subBar] = document.querySelectorAll('.bar');

    // populate categories
    catBar.innerHTML = '<span class="label">Categories</span>';
    for (const c in CATEGORIES) {
        const a = document.createElement('a');
        a.className = 'item' + (c === cat ? ' active' : '');
        a.href = '#' + c;
        a.textContent = NAMES[c];
        catBar.appendChild(a);
    }

    // populate subcategories
    subBar.innerHTML = '<span class="label">Subcategories</span>';
    (CATEGORIES[cat] || []).forEach(s => {
        const a = document.createElement('a');
        a.className = 'item' + (s === sub ? ' active' : '');
        a.href = '#' + cat + FRAGMENT_SEP + s;
        a.textContent = NAMES[s];
        subBar.appendChild(a);
    });
}

function render() {
    let [cat, sub] = location.hash.slice(1).split(FRAGMENT_SEP);

    // use default categories if invalid
    if (!CATEGORIES[cat] || (sub && !CATEGORIES[cat].includes(sub))) {
        cat = DEFAULTS.cat;
        sub = DEFAULTS.sub;
        location.hash = sub ? cat + FRAGMENT_SEP + sub : cat;
    }

    // render category/subcategory bars
    renderBars(cat, sub)
}

// use fragments as the hook to set categories
window.addEventListener('hashchange', render);
window.dispatchEvent(new HashChangeEvent('hashchange'));

