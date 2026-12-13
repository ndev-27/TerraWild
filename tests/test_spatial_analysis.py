"""Geometry below is synthetic and used only to test the calculations."""
import geopandas as gpd
import pytest
from shapely.geometry import Point, box
from utils.data_loader import to_frame
from utils.spatial_utils import area_km2, edge_distance_km, validate_bbox


def test_area_one_degree_cell_at_equator():
    cell = gpd.GeoDataFrame(geometry=[box(0, 0, 1, 1)], crs="EPSG:4326")
    assert area_km2(cell).iloc[0] == pytest.approx(12309, rel=0.01)


def test_distance_one_degree_latitude():
    assert edge_distance_km(Point(78, 20), Point(78, 21)) == pytest.approx(110.7, rel=0.01)


def test_touching_patches_have_zero_distance():
    assert edge_distance_km(box(78, 20, 78.1, 20.1), box(78.1, 20, 78.2, 20.1)) < 0.001


def test_invalid_bbox():
    with pytest.raises(ValueError):
        validate_bbox((10, 0, 5, 1))


def test_records_without_coordinates_are_dropped():
    df = to_frame([{"key": 1, "decimalLatitude": 1, "decimalLongitude": 2,
                    "eventDate": "2020"}, {"key": 2}])
    assert len(df) == 1 and df["date"].isna().all()
