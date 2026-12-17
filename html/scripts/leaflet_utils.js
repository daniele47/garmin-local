import { LeafletMap, Canvas, TileLayer, LayersControl } from '../vendor/leaflet/leaflet.js';

const maps = [];

export function createMap(dom, options = {}) {
    const tiles = [
        {
            "openstreetmap": {
                "name": "OpenStreetMap",
                "url": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
                "attribution": "&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a> contributors",
                "maxZoom": 19
            }
        },
        {
            "opentopomap": {
                "name": "OpenTopoMap",
                "url": "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
                "attribution": "&copy; <a href=\"https://opentopomap.org/\">OpenTopoMap</a> (CC-BY-SA) &copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a> contributors",
                "maxZoom": 17
            }
        },
        {
            "esri-satellite": {
                "name": "Esri Satellite",
                "url": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                "attribution": "Tiles &copy; Esri, Vantor, Earthstar Geographics, and the GIS User Community",
                "maxZoom": 19
            }
        },
        {
            "cyclosm": {
                "name": "CyclOSM",
                "url": "https://{s}.tile-cyclosm.openstreetmap.fr/cyclosm/{z}/{x}/{y}.png",
                "attribution": "&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a> contributors · <a href=\"https://www.cyclosm.org/\">CyclOSM</a>",
                "maxZoom": 20
            }
        },
        {
            "opnvkarte": {
                "name": "ÖPNVKarte",
                "url": "https://tile.memomaps.de/tilegen/{z}/{x}/{y}.png",
                "attribution": "Map &copy; <a href=\"https://memomaps.de/\">memomaps.de</a> (CC-BY-SA) · &copy; OpenStreetMap contributors",
                "maxZoom": 18
            }
        },
        {
            "queeniemella": {
                "name": "Queeniemella",
                "url": "https://basemap.queeniemella.cc/tiles/countries/{z}/{x}/{y}.png",
                "attribution": "&copy; queeniemella &copy; OpenStreetMap contributors",
                "maxZoom": 20
            }
        }, {
            "stadia-osm-bright": {
                "name": "Alidade OSM Bright",
                "url": "https://tiles.stadiamaps.com/tiles/osm_bright/{z}/{x}/{y}{r}.png",
                "attribution": "&copy; <a href=\"https://stadiamaps.com/attribution/\">Stadia Maps</a> &copy; <a href=\"https://openmaptiles.org/\">OpenMapTiles</a> &copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a> contributors",
                "maxZoom": 20
            }
        }, {
            "stadia-alidade-smooth": {
                "name": "Alidade Smooth",
                "url": "https://tiles.stadiamaps.com/tiles/alidade_smooth/{z}/{x}/{y}{r}.png",
                "attribution": "&copy; <a href=\"https://stadiamaps.com/attribution/\">Stadia Maps</a> &copy; <a href=\"https://openmaptiles.org/\">OpenMapTiles</a> &copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a> contributors",
                "maxZoom": 20
            }
        }, {
            "stadia-alidade-smooth-dark": {
                "name": "Alidade Smooth Dark",
                "url": "https://tiles.stadiamaps.com/tiles/alidade_smooth_dark/{z}/{x}/{y}{r}.png",
                "attribution": "&copy; <a href=\"https://stadiamaps.com/attribution/\">Stadia Maps</a> &copy; OpenMapTiles &copy; OpenStreetMap contributors",
                "maxZoom": 20
            }
        }, {
            "stadia-alidade-satellite": {
                "name": "Alidade Satellite",
                "url": "https://tiles.stadiamaps.com/tiles/alidade_satellite/{z}/{x}/{y}{r}.jpg",
                "attribution": "&copy; CNES, Distribution Airbus DS, &copy; Airbus DS, &copy; PlanetObserver (Contains Copernicus Data) | &copy; <a href=\"https://stadiamaps.com/attribution/\">Stadia Maps</a> &copy; OpenMapTiles &copy; OpenStreetMap contributors",
                "maxZoom": 20
            }
        }, {
            "topplusopen-color": {
                "name": "TopPlusOpen Color",
                "url": "https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/web/default/WEBMERCATOR/{z}/{y}/{x}.png",
                "attribution": "&copy; <a href=\"https://www.bkg.bund.de/\">BKG</a> (dl-de/by-2-0)",
                "maxZoom": 18
            }
        }, {
            "topplusopen-grey": {
                "name": "TopPlusOpen Grey",
                "url": "https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/web_grau/default/WEBMERCATOR/{z}/{y}/{x}.png",
                "attribution": "&copy; <a href=\"https://www.bkg.bund.de/\">BKG</a> (dl-de/by-2-0)",
                "maxZoom": 18
            }
        }
    ];

    const overlays = [
        {
            "openrailwaymap": {
                "name": "OpenRailwayMap",
                "url": "https://tiles.openrailwaymap.org/standard/{z}/{x}/{y}.png",
                "attribution": "&copy; OpenRailwayMap · OpenStreetMap contributors",
                "maxZoom": 19
            }
        }
    ];

    const baseLayers = {};
    const overlayLayers = {};
    let defaultLayer = null;

    for (const tile of tiles) {
        const [_, config] = Object.entries(tile)[0];
        const layer = new TileLayer(config.url, {
            maxZoom: config.maxZoom,
            attribution: config.attribution
        });
        baseLayers[config.name] = layer;
        if (!defaultLayer) {
            defaultLayer = layer;
        }
    }
    for (const tile of overlays) {
        const [_, config] = Object.entries(tile)[0];
        const layer = new TileLayer(config.url, {
            maxZoom: config.maxZoom,
            attribution: config.attribution
        });
        overlayLayers[config.name] = layer;
    }

    const map = new LeafletMap(dom, {
        renderer: new Canvas(),
        layers: defaultLayer ? [defaultLayer] : [],
        ...options
    });

    map.attributionControl.setPrefix(false);

    new LayersControl(baseLayers, overlayLayers).addTo(map);

    maps.push(map);
    return map;
}

export function destroyAllMaps() {
    while (maps.length) {
        const map = maps.pop();
        map.off();
        map.remove();
    }
}
