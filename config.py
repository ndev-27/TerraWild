"""Central settings. Bounding boxes are (min_lon, min_lat, max_lon, max_lat) in WGS84.
They are approximate study windows, not official ecological boundaries."""
GBIF_API = "https://api.gbif.org/v1"
USER_AGENT = "TerraWild/0.1 (research prototype)"
TIMEOUT = 30
PAGE_SIZE = 300          # GBIF maximum per request
MAX_RECORDS = 3000

SPECIES = ["Elephas maximus", "Panthera tigris", "Panthera pardus",
           "Loxodonta africana", "Ursus arctos"]
REGIONS = {
    "Central India": (76.0, 19.5, 83.0, 24.5),
    "Western Ghats": (73.0, 8.0, 78.0, 21.0),
    "Serengeti-Mara": (33.5, -3.5, 36.0, -1.0),
    "Greater Yellowstone": (-111.8, 43.3, -109.0, 45.8),
}

WORLDCOVER = ("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
              "ESA_WorldCover_10m_2021_v200_{tile}_Map.tif")
TREE_CLASS = 10
OVERPASS = "https://overpass-api.de/api/interpreter"
MAX_PATCHES = 150
