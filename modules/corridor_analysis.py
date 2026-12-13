"""Distance-threshold connectivity. Links are hypotheses, NOT observed movement."""
import geopandas as gpd
from shapely import shortest_line


def candidate_links(patches, max_km=2.0):
    """Link patches within max_km; return (links, patches with a 'group' column)."""
    out = patches.copy()
    rows, parent = [], list(range(len(out)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    if len(out) > 1:
        m = out.to_crs(out.estimate_utm_crs())
        geoms, ids = list(m.geometry), list(out.patch_id)
        for i, a in enumerate(geoms):
            for j in range(i + 1, len(geoms)):
                d = a.distance(geoms[j])
                if d <= max_km * 1000:
                    rows.append({"from_patch": ids[i], "to_patch": ids[j], "gap_km": d / 1000,
                                 "geometry": shortest_line(a, geoms[j])})
                    parent[root(j)] = root(i)
        crs = m.crs
    else:
        crs = "EPSG:4326"
    out["group"] = [root(i) + 1 for i in range(len(out))]
    links = gpd.GeoDataFrame(rows, columns=["from_patch", "to_patch", "gap_km", "geometry"],
                             geometry="geometry", crs=crs).to_crs("EPSG:4326")
    return links, out
