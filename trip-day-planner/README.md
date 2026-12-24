# Trip day planner prompt kit

Plan a trip with an agent, then carry it as a page on your phone. The kit works in two stages:

1. **The itinerary, as a Claude Doc.** You and the agent work out where to go, how to get there, what to book and what each day looks like. This is where decisions are made.
2. **The day planner, as a Claude artifact.** The agent turns the doc into a page that shows each day hour by hour, with maps, directions, opening hours, prices and photos.

When plans change, the doc changes first and the planner follows.

![A day in the example planner](examples/kyoto-preview.png)

The example is an invented trip to Kyoto. To try it, download this directory and open [examples/kyoto/index.html](examples/kyoto/index.html) in a browser. Its itinerary is [examples/kyoto-itinerary.md](examples/kyoto-itinerary.md).

## What the planner shows

- Each day as a 24-hour calendar, a journal, or a strip with one step at a time.
- An overview map with every stop, for the whole stay or one day. Tap a pin to jump to that stop.
- Every journey broken into legs, with a picture of the real route on a real map and a button for live directions in your map app.
- Clocks for home, and when it is a good time to call someone there.
- What is booked, what is still to book, and what is optional.
- Sleep against a target you set, and what the bathroom is like.

Home clocks, call times, the sleep target and photos are optional.

## Prompts

- [Plan the trip in a doc](prompt-itinerary-doc.md)
- [Build the planner from the doc](prompt-day-planner.md)
- [Update both when plans change](prompt-update-trip.md)

## Use the kit

You need an agent that can read this directory, search the web, run Python and use a web browser. The kit works best in T3 Code, where the agent takes the route pictures in the side panel and you can watch. In other apps it uses their built-in browser, your own Chrome through an extension, or a window it opens on your screen. It starts signed out. To use your account, add "Use Google Maps signed in" to the request and sign in when it shows you the page. In Claude, connect Claude Docs and artifacts for the full flow. Without them, the itinerary is a Markdown file and the planner is a folder you open in a browser.

Give the agent one of these requests. Replace the example paths and details.

### 1. Plan the trip

```text
Read ~/public-prompts/trip-day-planner/prompt-itinerary-doc.md and follow it.
Trip: Lisbon and Porto, 1 to 8 May 2027, two people, from Denver.
Booked so far: flights. We like walking, seafood and slow mornings.
Create a Claude Doc. Ask me what you need to know, then write a first draft.
```

Go back and forth in the doc or in chat until every day has times. It is fine to leave some decisions open.

### 2. Build the planner

```text
Read ~/public-prompts/trip-day-planner/prompt-day-planner.md and follow it.
Itinerary: [link to the doc]
Output directory: /absolute/path/trips
Start with Lisbon only. I will look at it before you build Porto.
Publish it as a private artifact.
```

Open the link on your phone. Bookmark it: updates keep the same address.

### 3. Update both

```text
Read ~/public-prompts/trip-day-planner/prompt-update-trip.md and follow it.
Itinerary: [link to the doc]
Planner files: /absolute/path/trips/lisbon
Changes: the hotel is booked, and we want to drop the castle on Sunday.
List what this affects before you edit.
```

Use the same prompt a few weeks before you leave to check opening hours, prices and timetables again.

## Keep private things private

A new artifact is private until you share it. After that, anyone who can open the page can also read its data files. The prompts keep booking references, ticket and passport numbers, door codes and home addresses out of both the doc and the planner, and the checker looks for them. It catches common patterns, not everything, so read through the page before you share it.

## Files

- `templates/itinerary.md`: outline for the doc.
- `templates/planner/`: the page and a starter data file. The page is the same for every trip.
- [trip-data.md](trip-data.md): every setting and field in the data file.
- [map-screenshots.md](map-screenshots.md): how the agent takes the route pictures, and which browser and map to use.
- `scripts/check_trip.py`: finds legs that do not add up, visits outside opening hours, overlaps, missing travel, short nights, journeys that take longer than planned, missing pictures and private details.
- `scripts/draw_maps.py`: draws the overview maps, with English or other Latin-script names where the map data has them.
- `scripts/route_shots.py`: lists the journeys with links to their directions, and files each route picture.
- `scripts/fetch_photos.py`: finds freely licensed photos and records their credits.
- `scripts/test_kit.py`: tests the scripts with the example, offline.
- `examples/`: the invented Kyoto trip.

## Set up and verify

The scripts need Python 3.9 or later. Run from this directory:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/test_kit.py
.venv/bin/python scripts/check_trip.py examples/kyoto
```

The checker tests the plan against the data in the file. It cannot tell whether an opening time or a coordinate is true.

## Maps and photos

- **Overview maps** are drawn from [OpenFreeMap](https://openfreemap.org/) data, which is free and needs no account. Its [terms](https://openfreemap.org/tos/) allow downloads of up to 3,000 tiles and 50 MB at a time. The script stops at 1,000 tiles, keeps them for reuse, and names itself in each request. The four-day example needed 10. For another server with OpenMapTiles data, use `--source` and `--credit`. Keep the credit on the maps. Do not point the script at `tile.openstreetmap.org`: its policy does not allow fetching maps ahead of time.
- **Route pictures** are screenshots of a map service, taken one at a time in a browser. Google Maps is a good choice for a planner you keep private, but its terms limit republishing its maps. The example here is public, so its pictures come from [Transitous](https://transitous.org/) and [openstreetmap.org](https://www.openstreetmap.org/), which use open data. See [Choose the map](map-screenshots.md#choose-the-map).
- **Coordinates.** The kit does not look up addresses for you. If your agent uses OpenStreetMap's Nominatim search, it must follow the [Nominatim policy](https://operations.osmfoundation.org/policies/nominatim/): at most one request a second, results kept, and no personal data.
- **Photos** come from Wikimedia Commons. The script accepts only public domain, CC0, CC BY and CC BY-SA files, and the page shows each credit.

Example overview maps: © [OpenMapTiles](https://openmaptiles.org/) © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), from data available under the Open Database License. Example route pictures: © OpenStreetMap contributors, with [timetable sources](https://transitous.org/sources/) listed by Transitous. Example photos keep their own licences, listed in [examples/kyoto/media.js](examples/kyoto/media.js) and under each photo on the page. They have been resized. The preview image above shows two of them: the gates by Basile Morin and the market stall by Hyppolyte de Saint-Rambert, both CC BY-SA 4.0.
