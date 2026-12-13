"""Proximity screening. Proximity is not evidence of conflict."""
import numpy as np


def nearest_m(source, target):
    """Distance in metres from each source geometry to the nearest target (NaN if none)."""
    if target.empty:
        return np.full(len(source), np.nan)
    union = target.to_crs(source.crs).geometry.union_all()
    return source.geometry.distance(union).to_numpy()


def screen(patches, observations, roads, places, near_m=500):
    """patches and observations are GeoDataFrames in WGS84."""
    crs = patches.estimate_utm_crs()
    p, o, r, s = (g.to_crs(crs) for g in (patches, observations, roads, places))
    out, obs = patches.copy(), observations.copy()
    out["road_m"], out["settlement_m"] = nearest_m(p, r), nearest_m(p, s)
    network = r.geometry.union_all()
    out["road_km_inside"] = [g.intersection(network).length / 1000 for g in p.geometry]
    out["records_nearby"] = [int((o.distance(g) <= near_m).sum()) for g in p.geometry]
    close = (out.road_m <= near_m) | (out.settlement_m <= near_m)
    out["screening"] = np.select(
        [close & (out.records_nearby > 0), close],
        ["Research priority", "Near infrastructure, no records"], "Not flagged")
    obs["road_m"], obs["settlement_m"] = nearest_m(o, r), nearest_m(o, s)
    obs["patch_m"] = nearest_m(o, p)
    return out, obs
