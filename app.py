import streamlit as st
from modules import landscape_page, wildlife_mapping

st.set_page_config(page_title="TerraWild", layout="wide")
st.title("TerraWild")
st.write("Wildlife habitat and movement research, built on open geospatial data.")
view = st.sidebar.radio("View", ["Observations", "Habitat and human analysis"])
if view == "Observations":
    wildlife_mapping.render()
else:
    landscape_page.render()
st.divider()
st.caption("Occurrence data: GBIF.org (check each record's licence; use a GBIF download DOI "
           "for publications). Basemap: © OpenStreetMap contributors.")
