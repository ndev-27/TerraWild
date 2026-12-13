import folium
from folium.plugins import MarkerCluster


def observation_map(df, bbox):
    min_lon, min_lat, max_lon, max_lat = bbox
    fmap = folium.Map(tiles="OpenStreetMap", control_scale=True)
    folium.Rectangle([[min_lat, min_lon], [max_lat, max_lon]],
                     color="#8A6A3F", fill=False, tooltip="Study area").add_to(fmap)
    cluster = MarkerCluster(name="GBIF observations").add_to(fmap)
    for row in df.itertuples():
        date = row.date.date() if row.date == row.date else "date unknown"
        folium.CircleMarker(
            [row.decimalLatitude, row.decimalLongitude], radius=5,
            color="#1F4D3A", fill=True, fill_opacity=0.8,
            popup=folium.Popup(
                f"{date}<br><a href='https://www.gbif.org/occurrence/{int(row.key)}' "
                "target='_blank'>GBIF record</a>", max_width=220),
        ).add_to(cluster)
    folium.LayerControl().add_to(fmap)
    fmap.fit_bounds([[min_lat, min_lon], [max_lat, max_lon]])
    return fmap
