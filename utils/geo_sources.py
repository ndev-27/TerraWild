"""Land cover (ESA WorldCover 2021) and roads/settlements (OpenStreetMap)."""
import math
import geopandas as gpd
import rasterio
import requests
from rasterio.merge import merge
from shapely.geometry import LineString, Point
import config
from utils.data_loader import DataError


def tile_names(bbox):
    """WorldCover tiles are 3x3 degrees, named by their south-west corner."""
    w, s, e, n = bbox
    start = lambda v: math.floor(v / 3) * 3
    return [f"{'N' if y >= 0 else 'S'}{abs(y):02d}{'E' if x >= 0 else 'W'}{abs(x):03d}"
            for y in range(start(s), math.ceil(n), 3)
            for x in range(start(w), math.ceil(e), 3)]


def fetch_landcover(bbox):
    """Read only the study window, resampled to about 30 m (at most ~1500 px wide)."""
    w, s, e, n = bbox
    res = max(30 / 111_320, max(e - w, n - s) / 1500)
    sources = []
    try:
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
            for tile in tile_names(bbox):
                sources.append(rasterio.open(config.WORLDCOVER.format(tile=tile)))
            data, transform = merge(sources, bounds=bbox, res=res, nodata=0)
    except rasterio.errors.RasterioError as exc:
        raise DataError(f"Could not read ESA WorldCover: {exc}") from exc
    finally:
        for src in sources:
            src.close()
    return data[0], transform


def parse_osm(elements):
    roads, places = [], []
    for el in elements:
        tags = el.get("tags", {})
        if el["type"] == "way" and len(el.get("geometry", [])) > 1:
            roads.append({"type": tags.get("highway"), "name": tags.get("name", ""),
                          "geometry": LineString([(p["lon"], p["lat"]) for p in el["geometry"]])})
        elif el["type"] == "node" and "place" in tags:
            places.append({"type": tags["place"], "name": tags.get("name", ""),
                           "geometry": Point(el["lon"], el["lat"])})
    frame = lambda rows: gpd.GeoDataFrame(
        rows, columns=["type", "name", "geometry"], geometry="geometry", crs="EPSG:4326")
    return frame(roads), frame(places)


def fetch_osm(bbox):
    w, s, e, n = bbox
    box = f"({s},{w},{n},{e})"
    query = (f'[out:json][timeout:60];(way["highway"~"^(motorway|trunk|primary|secondary|tertiary)$"]{box};'
             f'node["place"~"^(city|town|village|hamlet)$"]{box};);out geom;')
    try:
        r = requests.post(config.OVERPASS, data={"data": query},
                          headers={"User-Agent": config.USER_AGENT}, timeout=90)
        r.raise_for_status()
        body = r.json()
    except (requests.RequestException, ValueError) as exc:
        raise DataError(f"OpenStreetMap (Overpass) is unavailable or busy: {exc}") from exc
    if "remark" in body:  # Overpass reports partial results this way
        raise DataError(f"Overpass returned incomplete data: {body['remark']}")
    return parse_osm(body.get("elements", []))
