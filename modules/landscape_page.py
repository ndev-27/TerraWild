"""Streamlit page for the three spatial modules (one shared study area)."""
import datetime as dt
import math
import folium
import geopandas as gpd
import streamlit as st
from streamlit_folium import st_folium
import config
from modules.corridor_analysis import candidate_links
from modules.habitat_analysis import extract_patches, fragmentation_metrics
from modules.human_wildlife import screen
from utils import data_loader as dl, geo_sources as gs
from utils.spatial_utils import validate_bbox

landcover = st.cache_data(ttl=86400, max_entries=3, show_spinner="Reading land cover…")(gs.fetch_landcover)
osm = st.cache_data(ttl=86400, max_entries=3, show_spinner="Fetching OpenStreetMap…")(gs.fetch_osm)


@st.cache_data(ttl=3600, show_spinner="Fetching GBIF records…")
def records(name, bbox, start, end):
    return dl.fetch_occurrences(dl.match_species(name), bbox, start, end, config.MAX_RECORDS)


def square(lat, lon, size_km):
    dy = size_km / 2 / 111.32
    dx = dy / math.cos(math.radians(lat))
    return validate_bbox(tuple(round(v, 5) for v in (lon - dx, lat - dy, lon + dx, lat + dy)))


def draw(bbox, layers):
    """layers: (name, GeoDataFrame, colour, tooltip columns)."""
    w, s, e, n = bbox
    fmap = folium.Map(control_scale=True)
    for name, gdf, colour, fields in layers:
        if gdf.empty:
            continue
        folium.GeoJson(
            gdf[[*fields, "geometry"]].to_json(), name=name,
            style_function=lambda f, c=colour: {"color": c, "fillColor": c, "weight": 2},
            marker=folium.CircleMarker(radius=4, fill=True),
            tooltip=folium.GeoJsonTooltip(fields) if fields else None).add_to(fmap)
    folium.LayerControl().add_to(fmap)
    fmap.fit_bounds([[s, w], [n, e]])
    st_folium(fmap, height=520, use_container_width=True, returned_objects=[], key=layers[-1][0])


def downloads(gdf, name):
    a, b = st.columns(2)
    a.download_button(f"{name} table (CSV)", gdf.drop(columns="geometry").to_csv(index=False),
                      f"{name}.csv", "text/csv")
    b.download_button(f"{name} layer (GeoJSON)", gdf.to_json(), f"{name}.geojson",
                      "application/geo+json")


def render():
    with st.sidebar.form("area_form"):
        lat = st.number_input("Centre latitude", -55.0, 75.0, 22.30, format="%.4f")
        lon = st.number_input("Centre longitude", -179.0, 179.0, 80.60, format="%.4f")
        size = st.slider("Study square side (km)", 5, 30, 15)
        min_ha = st.number_input("Minimum patch size (ha)", 1, 1000, 25)
        iso = st.slider("Isolated if nearest patch is beyond (km)", 0.1, 5.0, 0.5)
        gap = st.slider("Candidate link: maximum gap (km)", 0.1, 5.0, 1.0)
        species = st.selectbox("Species", config.SPECIES, accept_new_options=True)
        near = st.slider("Proximity distance (m)", 100, 2000, 500, 100)
        if st.form_submit_button("Run analysis"):
            st.session_state.area = (lat, lon, size, min_ha, iso, gap, species, near)
    if "area" not in st.session_state:
        st.info("Set a study area, then select Run analysis.")
        return
    lat, lon, size, min_ha, iso, gap, species, near = st.session_state.area
    bbox = square(lat, lon, size)
    try:
        data, transform = landcover(bbox)
    except dl.DataError as exc:
        st.error(str(exc))
        return
    patches, cover, omitted = extract_patches(data, transform, bbox, config.TREE_CLASS,
                                              min_ha, config.MAX_PATCHES)
    if patches.empty:
        st.warning("No tree-cover patches of that size. Try a smaller minimum or another area.")
        return
    links, patches = candidate_links(fragmentation_metrics(patches, iso), gap)
    tab1, tab2, tab3 = st.tabs(["Habitat fragmentation", "Potential corridors", "Human overlap"])
    patch_layer = ("Tree-cover patches", patches, "#1F4D3A", ["patch_id", "area_ha"])

    with tab1:
        a, b, c = st.columns(3)
        a.metric("Tree cover in window", f"{cover:.1f}%")
        b.metric("Patches analysed", len(patches))
        c.metric("Isolated patches", int(patches.isolated.sum()))
        if omitted:
            st.warning(f"{omitted} smaller patches omitted; distances ignore them. Raise the minimum size.")
        draw(bbox, [patch_layer, ("Isolated", patches[patches.isolated], "#B5652B", ["patch_id", "nearest_km"])])
        st.dataframe(patches.drop(columns="geometry"), hide_index=True)
        downloads(patches, "habitat_patches")
        with st.expander("Method and limits"):
            st.markdown("ESA WorldCover 2021 v200 (CC BY 4.0), tree-cover class, resampled to about 30 m; "
                        "8-neighbour pixels form a patch. Area uses equal-area EPSG:6933; edge distance "
                        "and shape index use local UTM. Tree cover includes some plantations. Edge-touching "
                        "patches are truncated, and neighbours outside the window are unseen.")
    with tab2:
        st.warning("Model-generated potential links. These are not verified wildlife movement routes.")
        st.write(f"{len(links)} links; {patches.group.nunique()} connected groups.")
        draw(bbox, [patch_layer, ("Potential links (model)", links, "#C08A1E", ["from_patch", "to_patch", "gap_km"])])
        downloads(links, "potential_links")
        with st.expander("Method and limits"):
            st.markdown("Patches whose edges are within the chosen gap get a straight shortest line; linked "
                        "patches form a group. Ignores species movement ability, terrain, rivers, land use "
                        "and roads. Validate with telemetry, camera traps or field surveys.")
    with tab3:
        try:
            roads, places = osm(bbox)
            df, total = records(species, bbox, "1900-01-01", str(dt.date.today()))
        except dl.DataError as exc:
            st.error(str(exc))
            return
        # Imprecise coordinates cannot support proximity analysis.
        df = df[~(df.coordinateUncertaintyInMeters > near)]
        obs = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.decimalLongitude, df.decimalLatitude),
                               crs="EPSG:4326")
        obs["date"] = obs["date"].astype(str)
        result, obs = screen(patches, obs, roads, places, near)
        st.caption(f"{len(obs)} usable records ({total} GBIF matches), {len(roads)} road segments, "
                   f"{len(places)} settlement points.")
        if roads.empty or places.empty:
            st.warning("A missing OSM layer may mean unmapped data, not absent infrastructure.")
        draw(bbox, [patch_layer,
                    ("Research priority", result[result.screening == "Research priority"], "#A33B2A", ["patch_id"]),
                    ("Roads", roads, "#555555", ["type"]), ("Settlements", places, "#6B4A8A", ["name"]),
                    ("Observations", obs, "#0B6E99", ["key"])])
        st.dataframe(result.drop(columns="geometry"), hide_index=True)
        downloads(result, "proximity_screening")
        downloads(obs, "observation_proximity")
        with st.expander("Method and limits"):
            st.markdown(f"Distances in local UTM. A patch is a research priority if a road or settlement is "
                        f"within {near} m and at least one record is within {near} m. Records less precise than "
                        "that are excluded; unknown precision is kept. Roads are tertiary class and above; "
                        "settlements are OSM place points, not built-up edges. Data © OpenStreetMap "
                        "contributors (ODbL). Proximity does not prove conflict.")

