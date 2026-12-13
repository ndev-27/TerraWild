"""GBIF access. Every record shown in the app comes from this API."""
import pandas as pd
import requests
import config

COLUMNS = ["key", "species", "decimalLatitude", "decimalLongitude", "eventDate",
           "basisOfRecord", "coordinateUncertaintyInMeters", "datasetKey", "license"]


class DataError(Exception):
    """Raised with a message that is safe to show to the user."""


def _get(path, params):
    try:
        r = requests.get(f"{config.GBIF_API}{path}", params=params,
                         headers={"User-Agent": config.USER_AGENT}, timeout=config.TIMEOUT)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError) as exc:
        raise DataError(f"GBIF is unavailable or returned an error: {exc}") from exc


def match_species(name):
    """Resolve a scientific name to a GBIF taxon key."""
    m = _get("/species/match", {"name": name, "kingdom": "Animalia"})
    if m.get("matchType") in (None, "NONE", "HIGHERRANK") or "usageKey" not in m:
        raise DataError(f"No GBIF species match for '{name}'. Check the scientific name.")
    return m["usageKey"]


def to_frame(records):
    df = pd.DataFrame(records).reindex(columns=COLUMNS)
    df = df.dropna(subset=["decimalLatitude", "decimalLongitude"]).drop_duplicates("key")
    # Keep the calendar day only; partial or missing dates become NaT.
    df["date"] = pd.to_datetime(df["eventDate"].astype("string").str[:10],
                                format="%Y-%m-%d", errors="coerce")
    return df.reset_index(drop=True)


def fetch_occurrences(taxon_key, bbox, start, end, limit):
    """Return (dataframe, total number of matches in GBIF)."""
    min_lon, min_lat, max_lon, max_lat = bbox
    records, total = [], 0
    while len(records) < limit:
        page = _get("/occurrence/search", {
            "taxonKey": taxon_key,
            "decimalLongitude": f"{min_lon},{max_lon}",
            "decimalLatitude": f"{min_lat},{max_lat}",
            "eventDate": f"{start},{end}",
            "hasCoordinate": "true",
            "hasGeospatialIssue": "false",
            "occurrenceStatus": "PRESENT",
            "limit": min(config.PAGE_SIZE, limit - len(records)),
            "offset": len(records),
        })
        total = page.get("count", 0)
        records += page.get("results", [])
        if page.get("endOfRecords", True) or not page.get("results"):
            break
    return to_frame(records), total
