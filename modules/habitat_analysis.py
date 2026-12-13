"""Fragmentation: tree-cover pixels -> patches -> area, shape and separation."""
import math
import geopandas as gpd
import numpy as np
from rasterio.features import shapes
from shapely import make_valid
from shapely.geometry import box, shape
from utils.spatial_utils import EQUAL_AREA


def extract_patches(data, transform, bbox, tree_class=10, min_ha=25, max_patches=150):
    """Return (patches in WGS84, total tree-cover % of window, patches omitted by cap)."""
    mask = data == tree_class
    valid = data != 0
    cover = 100 * mask.sum() / max(valid.sum(), 1)
    geoms = [make_valid(shape(g)) for g, _ in
             shapes(mask.astype(np.uint8), mask=mask, connectivity=8, transform=transform)]
    gdf = gpd.GeoDataFrame(geometry=geoms, crs="EPSG:4326")
    gdf["area_ha"] = gdf.to_crs(EQUAL_AREA).area / 1e4
    gdf = gdf[gdf.area_ha >= min_ha].sort_values("area_ha", ascending=False)
    omitted = max(len(gdf) - max_patches, 0)
    gdf = gdf.head(max_patches).reset_index(drop=True)
    gdf.insert(0, "patch_id", range(1, len(gdf) + 1))
    # Patches cut by the window edge have only a lower-bound area.
    edge = box(*bbox).exterior.buffer(abs(transform.a))
    gdf["touches_edge"] = gdf.intersects(edge)
    return gdf, float(cover), omitted


def fragmentation_metrics(patches, isolation_km=1.0):
    """Nearest edge-to-edge distance (local UTM) and shape index (1 = circle)."""
    out = patches.copy()
    if out.empty:
        return out
    m = out.to_crs(out.estimate_utm_crs())
    nearest = []
    for i, geom in enumerate(m.geometry):
        d = m.geometry.distance(geom).drop(m.index[i])
        nearest.append(d.min() / 1000 if len(d) else float("nan"))
    out["nearest_km"] = nearest
    out["shape_index"] = m.length / (2 * np.sqrt(math.pi * m.area))
    out["isolated"] = out["nearest_km"] > isolation_km
    return out
