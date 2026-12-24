# Build the day planner from the itinerary

Turn a finished itinerary doc into a day planner: a page the traveller opens on their phone to see where they need to be, how to get there and what is nearby. It shows each day as a 24-hour calendar, a journal, or a strip with maps.

The page is the same for every trip. You copy it, write one data file, run the scripts, and take a picture of each route in a browser. Read [trip-data.md](trip-data.md) before writing data.

## Before you start

- **The doc is the source.** Read all of it, and use nothing from memory or earlier chats that contradicts it. If a day plan is missing times, or two facts conflict, ask the traveller and fix the doc first.
- **One planner covers one base and one time zone.** For a trip with several bases, build the first planner, let the traveller react to it, and then build the others. Link neighbours to each other with `planner.links`.
- **Choose a lasting folder.** Keep the planner files somewhere that survives a restart, such as `trips/kyoto/` in the output folder. If they are ever lost, recover them from the published artifact.

## Build

1. Copy `templates/planner/index.html` into the planner folder. Change only its `<title>` line and the `claude:search` description line, which says in two or three plain sentences what the page is. Leave the rest of the file alone.
2. Write `data.js` following [trip-data.md](trip-data.md). Take the settings from **How we travel**.
3. Find coordinates for every place. A place's Wikipedia or Wikidata page usually has them, and most map apps show them for a dropped pin. Set `approx` when a point is only near the right spot. Do not send a home address to a lookup service.
4. Work out each journey leg by leg from a map app or timetable. Give each leg its minutes. They must add up to the slot, including walking to the platform and waiting.
5. Draw the overview maps, which show every stop with a numbered pin:

   ```sh
   .venv/bin/python scripts/draw_maps.py PLANNER_FOLDER
   ```

   Look at the finished maps. A pin in the wrong place means a wrong coordinate.
6. Take a picture of the route for every journey, following [map-screenshots.md](map-screenshots.md). Use the first browser on its list that you have. It must be one the traveller can see. If you are not in T3 Code, go on to the next one instead of stopping. The picture must be a real map with the real streets and lines. Never draw the route yourself or join the stops with straight lines.

   ```sh
   .venv/bin/python scripts/route_shots.py PLANNER_FOLDER list
   ```

   Where the map disagrees with the plan, fix the plan: the doc first, then `data.js`.
7. Add photos where they help the traveller recognise a place or a dish. Two per place is plenty.

   ```sh
   .venv/bin/python scripts/fetch_photos.py search "Nijo Castle Ninomaru palace"
   .venv/bin/python scripts/fetch_photos.py add PLANNER_FOLDER nijo-1 "File:Name.jpg" --alt "The palace gate"
   ```

   Open each photo and look at it before adding it. If it shows a typical dish, not that restaurant's own, say so in the place's `notes`.
8. Run the checker until it reports no errors. Fix each warning, or be able to say why it is right.

   ```sh
   .venv/bin/python scripts/check_trip.py PLANNER_FOLDER
   ```

It is fine to show the traveller an early version without pictures. Tell them what is missing. The planner is not finished until every journey has its route picture, and the checker reports an error until then.

## What goes on the page

- **Only what the doc says.** If you find something worth adding, such as a better route, put it in the doc first. Mark ideas and unbooked items with `status`.
- **Prices to pay are fine.** Amounts already paid, booking references, ticket numbers, door codes, email addresses and full names are not. Anyone who can open the page can read its data files.
- **Say what is uncertain** in `planner.notes`: when the doc was read, which facts are estimates, and what must be checked again.

## Look at it

Open `index.html` in a browser and go through every day in all three views, at desktop width and at about 390 pixels wide. Check light and dark. Look for:

- Times on the calendar that match the doc's day plan.
- A route picture on every journey, with the right start, end and line. Open one large.
- Overview maps with every pin in the right place.
- Titles that make sense on short blocks.
- Map links that open the right place. Try one stop and one journey.

Use the same browser as for the route pictures. If you have none, ask the traveller to go through this list, and say in your report that you have not seen the page.

## Publish

Publish the folder as a Claude artifact with your artifact tool: `index.html`, `data.js`, `media.js`, `img/`, `maps/` and `shots/`. Read that tool's guide first. New artifacts start private, so tell the traveller how to share it if they want to. If it will be public, check [which map the pictures come from](map-screenshots.md#choose-the-map) first. Without an artifact tool, the folder also works opened from disk or on any static web host.

Record the address and the published version in `planner.md` beside the files, with the doc's address. Do not put `planner.md` in the artifact. The update prompt uses it.

Then give the traveller the link, and list the unbooked items, the open decisions and anything you could not verify.
