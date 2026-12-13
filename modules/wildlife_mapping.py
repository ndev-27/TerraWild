"""Module 1: search, map, chart and export GBIF observations."""
import datetime as dt
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium
import config
from utils import data_loader as dl
from utils.map_utils import observation_map
from utils.spatial_utils import validate_bbox


@st.cache_data(ttl=3600, show_spinner="Fetching GBIF records…")
def load(name, bbox, start, end, limit):
    return dl.fetch_occurrences(dl.match_species(name), bbox, start, end, limit)


def render():
    with st.sidebar.form("search"):
        species = st.selectbox("Species", config.SPECIES, accept_new_options=True)
        region = st.selectbox("Region", list(config.REGIONS))
        today = dt.date.today()
        start = st.date_input("From", dt.date(2015, 1, 1), min_value=dt.date(1900, 1, 1))
        end = st.date_input("To", today)
        limit = st.slider("Maximum records", 300, config.MAX_RECORDS, 900, 300)
        submitted = st.form_submit_button("Search records")

    if submitted:
        if start > end:
            st.error("The start date must be before the end date.")
            return
        st.session_state.query = (species, region, str(start), str(end), limit)
    if "query" not in st.session_state:
        st.info("Choose a species and region, then select Search records.")
        return

    species, region, start, end, limit = st.session_state.query
    bbox = validate_bbox(config.REGIONS[region])
    try:
        df, total = load(species, bbox, start, end, limit)
    except dl.DataError as exc:
        st.error(str(exc))
        return
    st.subheader(f"{species}, {region}")
    if df.empty:
        st.warning("No matching records. This does not show the species is absent.")
        return

    st.caption(f"Showing {len(df):,} of {total:,} matching GBIF records. Records reflect "
               "where people observed and reported, not abundance or movement. "
               "Sensitive species locations may be generalised.")
    st_folium(observation_map(df, bbox), height=520, use_container_width=True,
              returned_objects=[])

    years = df["date"].dt.year.dropna().astype(int).value_counts().sort_index()
    st.plotly_chart(px.bar(x=years.index, y=years.values,
                           labels={"x": "Year", "y": "Records shown"},
                           color_discrete_sequence=["#1F4D3A"]))
    st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"),
                       "terrawild_observations.csv", "text/csv")
