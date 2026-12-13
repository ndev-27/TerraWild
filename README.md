# TerraWild
An open-source research prototype for exploring wildlife habitat and movement.
**Status: observations, fragmentation, potential links, human proximity.** It does not predict animal migration.

## Run on Windows (Python 3.11+)
    py -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python -m pytest
    streamlit run app.py

## Deploy
Push to GitHub, then create an app on Streamlit Community Cloud with `app.py` as the entry file.

## Data
GBIF occurrence API (https://www.gbif.org/developer/occurrence). OpenStreetMap basemap (ODbL).

## Limitations
Occurrence records have uneven sampling effort, location uncertainty and gaps.
Land cover: ESA WorldCover 2021 (https://esa-worldcover.org, CC BY 4.0). Method notes are shown in the app.
