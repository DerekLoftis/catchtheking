# CTK 2026 sensor charts

Water level charts for the 108 VIMS Tidewatch / StormSense sensors on the CTK 2026 ArcGIS Online map, for the six 2026 flood mapping events (each window is the event plus one day either side).

- `thumbs/<ID>_<event>_{tw,ss}.png`: popup thumbnails (observed = bold black, each 6-hourly forecast run = rainbow line, red oldest to purple newest).
- `chart.html?id=<ID>&event=<wr|sfm|ctk|ofm|fst|tg>&model=<tw|ss>`: full-screen interactive chart. Hovering a line paints that water level on the StormSense inundation grid and reports roads and buildings flooded.
- `data/<ID>_<event>.json`: series behind the charts (ft MLLW, times in epoch ms).
- `stations.json`, `coverage.csv`: sensor list and which events have observations / Tidewatch runs / StormSense runs.

Sensor data only. CTK volunteer marks are not stored here; the chart page reads them from the CTK 2026 ArcGIS Online layer when that layer is shared.

Sources: Tidewatch archive (TIDE), StormSense CREST archive and Oct 8-12 hindcasts, StormSense inundation grids. Leaflet 1.9.4 and proj4 2.11.0 are vendored in `lib/`.
