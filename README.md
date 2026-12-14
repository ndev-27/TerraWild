# TerraWild
**Wildlife habitat and connectivity intelligence from open geospatial data**

**[🌿 Try the live app](https://terrawild-3ksmapphk5uflkun3xmsgsc.streamlit.app/)**

![TerraWild habitat analysis](docs/images/02_fragmentation.png)

## Overview
TerraWild is a Streamlit GIS application for exploring wildlife observations, tree-cover
fragmentation, potential habitat links and proximity to roads and settlements.
It is a screening tool. It does not predict animal migration or prove human-wildlife conflict.

## Problem statement
Habitat patches can become separated by land-use change and infrastructure. TerraWild asks:
where are the patches, how far apart are they, and where might field research be useful?

## Features
- GBIF observation search by species, region and date, with clustered map and CSV export
- Tree-cover patch area, shape index and nearest-neighbour distance
- Model-generated potential links between patches
- Proximity screening against roads and settlements
- CSV and GeoJSON downloads

## Screenshots
| Observations | Fragmentation |
|---|---|
| ![Observations](docs/images/01_observations.png) | ![Fragmentation](docs/images/02_fragmentation.png) |
| **Potential links** | **Human overlap** |
| ![Links](docs/images/03_links.png) | ![Overlap](docs/images/04_overlap.png) |

## Architecture
```mermaid
flowchart LR
  A[GBIF] --> D[Data loaders]
  B[ESA WorldCover] --> D
  C[OpenStreetMap] --> D
  D --> E[Spatial analysis]
  E --> F[Streamlit dashboard]
```

## Datasets
| Dataset | Used for | Licence |
|---|---|---|
| [GBIF](https://www.gbif.org) occurrences | Observations | Varies by record |
| [ESA WorldCover 2021](https://esa-worldcover.org) | Tree cover | CC BY 4.0 |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Roads, settlements | ODbL |

## Methodology
1. Tree-cover pixels (about 30 m after resampling) are grouped into patches using 8-neighbour connectivity.
2. Area is calculated in EPSG:6933; distances are calculated in the local UTM zone.
3. Patches within a chosen edge gap are joined by a straight candidate link.
4. Patches near roads or settlements that also have nearby records are flagged for research.

## Installation (Windows)
```
git clone https://github.com/ndev-27/TerraWild.git
cd TerraWild
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

## Tests
```
.venv\Scripts\python.exe -m pytest
```

## Limitations
- Observation effort is uneven; no records does not mean a species is absent.
- Tree cover can include plantations.
- Links ignore terrain, species behaviour and barriers, and are not verified routes.
- OpenStreetMap coverage varies, and analysis is limited to small study windows.

## Future improvements
Resistance-based connectivity, land-cover change over time, and validation with tracking or camera-trap data.
