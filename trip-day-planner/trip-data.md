# Trip data reference

`data.js` holds one planner: its settings, places and days. The page reads it as it is, so nothing else needs changing. Start from `templates/planner/data.js`, and see [examples/kyoto/data.js](examples/kyoto/data.js) for a full one.

The file is `window.TRIP = { … };`. The object is strict JSON: double quotes, no comments, no trailing commas. `scripts/check_trip.py` reports unknown field names, so a typo cannot disappear quietly.

`media.js` is written by `draw_maps.py`, `route_shots.py` and `fetch_photos.py`. Leave it to them.

## Settings: `planner`

| Field | What it does |
| --- | --- |
| `title`, `zone` | Required. The base's name, and its time zone such as `Europe/Madrid`. **Every time in the file is in this zone.** |
| `localTitle`, `localLang` | The name in the local script, and its language code such as `ja` or `ar`. |
| `summary` | One or two sentences under the title: dates, where they stay, what is still to book. |
| `zoneLabel` | Short name for local time. Defaults to the title. |
| `clocks` | Other cities to show: `{"zone", "label", "short"}`. Usually home. Two at most, or the hour labels get crowded. The page works out each date's offset, including clock changes. |
| `calls` | Marks good hours to call someone: `{"zone", "label", "from", "to"}`, in their local time. Leave it out if nobody needs calling. |
| `sleepTarget` | Minutes of sleep to aim for, such as `450`. The traveller can adjust it on the page. `0` or missing turns it off. |
| `accent` | Header colour, dark enough for white text, such as `#1f5f8b`. |
| `mapApp` | `google`, `apple`, `osm` or `amap`, or your own (below). Defaults to `google`. |
| `links` | Neighbouring planners: `{"to": "prev" or "next", "label", "url"}`. Without `url`, it shows as not built yet. |
| `notes` | Short paragraphs for the foot of the page: when the doc was read, what is an estimate, what to check again. |

**Choosing the map app.** Use what the traveller has on their phone and what works where they are going. Google Maps has no walking or driving directions in South Korea and is unreliable in mainland China. For mainland China use `amap`: the page converts coordinates to the grid Amap uses. OpenStreetMap has no public transport directions.

For another app, give link patterns that it documents:

```json
"mapApp": {
  "label": "My Map",
  "pin": "https://maps.example.com/?q={name}&at={lat},{lon}",
  "route": "https://maps.example.com/go?from={fromLat},{fromLon}&to={toLat},{toLon}&by={mode}"
}
```

`route` also accepts `{fromName}` and `{toName}`. `{mode}` is `transit`, `drive`, `bike` or `walk`.

## Transit lines: `lines`

`"nara": {"name": "JR Nara Line", "color": "#9a5b1e"}`. Name the lines the traveller will look for on signs. Use the operator's colour when you can find it.

## Places: `places`

Each key is a short id. Only `name` is required.

| Field | What it holds |
| --- | --- |
| `local` | Name in the local script, to match signs or show a driver |
| `search` | Text that finds this place in the map app. Without it, links use coordinates. |
| `ll` | `[latitude, longitude]` in WGS84, the normal GPS grid. Coordinates copied from Amap or other Chinese maps are shifted by up to several hundred metres, so convert them first. |
| `approx` | `true` when the point is only near the right spot |
| `far` | `true` keeps an airport or the next city off the overview maps, so they stay zoomed in |
| `hours`, `open` | `hours` is the text shown. `open` is for the checker: `{"from", "to", "lastEntry", "closed": ["Mon"], "closedDates": ["2027-05-01"]}`, all optional. Fill in both. |
| `price` | With the currency, and "about" for estimates |
| `priority` | `high` shows *Must do*; `low` shows *If there is time* |
| `address`, `lines`, `notes` | `lines` lists ids from `lines` |
| `facts` | Extra rows: `[["Quiet time", "Before 08:30"]]`. A label starting with "Check" is shown in bold. |
| `menu` | `[["Dish", "price"]]` |
| `room` | For lodging: `[["Bathroom", "Shared, two showers"], ["Heating", "…"]]` |
| `photos` | Keys added by `fetch_photos.py`. Up to three show. |

## Days: `days`

`{"date": "2027-04-09", "title": "…", "note": "…", "items": […]}`. List every day in order. `note` is for something that affects the whole day, such as a public holiday.

If the traveller arrives from another base late at night, put the previous day in `prev`, in the same form. The page then shows what runs past midnight.

### Items

Every item needs `kind`, `start`, `end` and `title`. Times are `HH:MM`. Past midnight, keep counting: `"start": "23:00", "end": "30:30"` is 23:00 to 06:30 the next morning.

| `kind` | Use it for |
| --- | --- |
| `visit`, `food` | Stops |
| `travel` | Getting between places. Needs `legs`. |
| `train`, `flight` | A long journey, usually booked. End it on arrival. Add `legs` for a route picture and directions. |
| `airport` | Time at the airport. `steps` splits it: `[["Immigration", 45], ["Bags", 25]]` |
| `stay` | Check in, check out, rest |
| `free` | Unplanned time, packing |
| `sleep` | One each night, with `place` |
| `away` | The rest of the day in another base. Do not stretch a train to midnight to fill it. |

| Field | What it holds |
| --- | --- |
| `place` | Place id |
| `sub`, `note` | A short line under the title; a longer note |
| `status` | `booked`, `to book` or `idea` |
| `optional` | `true` gives it a dashed outline |
| `cost`, `facts`, `alternatives` | `alternatives` is `[["Taxi", "15 min, about ¥1,500"]]` |
| `link` | `{"url", "label"}`, for a timetable or booking page |
| `options` | On `sleep`: other bed and wake times, `{"label", "start", "end", "note"}` |
| `map` | On a journey, and rarely needed. A picture key of its own, such as `route:hotel>castle-by-taxi`, for when two journeys share a start and an end but go different ways. |

### Legs

```json
"legs": [
  {"mode": "walk", "from": "guesthouse", "to": "kyoto-stn", "min": 10},
  {"mode": "train", "line": "nara", "from": "kyoto-stn", "to": "inari-stn", "min": 11, "note": "5 min ride plus the wait"}
]
```

- `mode` is `walk`, `taxi`, `car`, `bus`, `metro`, `train`, `tram`, `ferry`, `cable` or `bike`.
- Each leg starts where the last one ended. Minutes must add up to the item's length, so put waiting and changing into a leg.
- Use the same `from` and `to` for walking inside a large place.
- Every journey between two places needs a picture of its route. [map-screenshots.md](map-screenshots.md) says how to take them.

### Optional stops

Mark the stop and the travel around it `optional`. On the travel item that leads to it, add `skip`: the route to take instead.

```json
"skip": {"title": "If you skip the shrine", "sub": "…", "start": "19:30", "end": "20:00", "cost": "…", "legs": […]}
```

## Files

```text
kyoto/
  index.html    the kit's page, with its title and description lines changed
  data.js       this file
  media.js      written by the scripts
  img/ maps/    photos and overview maps, written by the scripts
  shots/        route pictures, filed by route_shots.py
  planner.md    addresses and versions; stays on your computer
```
