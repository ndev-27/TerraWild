"""GIS maths. Degrees are not distances, so we project to metres before measuring."""
import geopandas as gpd

WGS84 = "EPSG:4326"
EQUAL_AREA = "EPSG:6933"   # global equal-area CRS, for areas


def validate_bbox(bbox):
    min_lon, min_lat, max_lon, max_lat = bbox
    if not (-180 <= min_lon < max_lon <= 180 and -90 <= min_lat < max_lat <= 90):
        raise ValueError("Invalid bounding box: check order and ranges.")
    return bbox


def area_km2(gdf):
    """Area of each polygon in square kilometres."""
    if gdf.crs is None:
        raise ValueError("GeoDataFrame has no CRS.")
    return gdf.to_crs(EQUAL_AREA).area / 1e6


def edge_distance_km(a, b):
    """Shortest edge-to-edge distance between two WGS84 geometries.
    Uses the local UTM zone, so it suits regional (not continental) extents."""
    pair = gpd.GeoSeries([a, b], crs=WGS84)
    metric = pair.to_crs(pair.estimate_utm_crs())
    return metric.iloc[0].distance(metric.iloc[1]) / 1000
