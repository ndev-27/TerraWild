"""All geometry and rasters here are SYNTHETIC, for testing only."""
import geopandas as gpd
import numpy as np
from rasterio.transform import from_origin
from shapely.geometry import LineString, Point, box
from modules.corridor_analysis import candidate_links
from modules.habitat_analysis import extract_patches, fragmentation_metrics
from modules.human_wildlife import screen
from utils.geo_sources import parse_osm, tile_names


def patches():
    data = np.full((100, 100), 30, np.uint8)
    data[10:40, 10:40] = 10
    data[10:40, 45:70] = 10   # ~520 m gap
    data[80:95, 80:95] = 10   # far away
    return extract_patches(data, from_origin(80, 22.01, .001, .001), (80, 21.91, 80.1, 22.01),
                           min_ha=1)[0]


def test_patches_and_isolation():
    m = fragmentation_metrics(patches(), 1.0)
    assert len(m) == 3 and m.isolated.sum() == 1
    assert 0.45 < m.nearest_km.min() < 0.6


def test_links_and_groups():
    links, p = candidate_links(patches(), 1.0)
    assert len(links) == 1 and p.group.nunique() == 2


def test_screening():
    p = patches()
    gdf = lambda g: gpd.GeoDataFrame(geometry=g, crs="EPSG:4326")
    out, obs = screen(p, gdf([Point(80.02, 21.99)]), gdf([LineString([(80, 21.99), (80.1, 21.99)])]),
                      gdf([]), 500)
    assert "Research priority" in set(out.screening) and obs.road_m.iloc[0] < 1
    assert obs.settlement_m.isna().all()


def test_tiles_and_empty_osm():
    assert tile_names((80.5, 22.2, 80.7, 22.4)) == ["N21E078"]
    assert all(f.empty for f in parse_osm([]))
