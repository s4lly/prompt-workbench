# Take the route pictures

Every journey in the planner shows a screenshot of a real map with its route: the streets, the line, the stations, the start and the end. You take these pictures in a web browser.

Never draw a route yourself, and never join the stops with straight lines. Nobody can follow that.

The pictures also test the plan. A map often shows that a walk takes longer than you wrote, or that a train does not go where you thought. When that happens, fix the doc, then `data.js`.

## Choose the browser

The traveller wants to watch, so use a browser they can see. Never take the pictures in a hidden (headless) one.

If they name a browser, use that. Otherwise use the first of these that you have. Go by your tools, not by the app you run in, and search for tools that load late before you decide one is missing. Not running in T3 Code is never a reason to stop.

1. **T3 Code's side panel** (`preview_*` tools). It works beside the chat, and the traveller can take control of the same tab.
2. **Another browser built into your app**, such as the browser pane in the Claude desktop app.
3. **The traveller's own browser**, through an extension such as Claude in Chrome. Ask once before you start, unless they already asked for it. Work in a new tab, and do not close or reload tabs you did not open.
4. **A browser window you open yourself**, driven with Playwright. See [Open a window yourself](#open-a-window-yourself). Ask before you install anything.

If one cannot open the page, or the same step fails twice, say so and go on to the next.

**If you have none of them**, help the traveller set up the third or fourth. If that fails, give them the links from step 1 of [Take them](#take-them), ask them to take the screenshots, and file those yourself. Either way, every journey gets its picture.

### Signed in or signed out

Start signed out, in a private tab such as T3 Code's Incognito profile. Directions need no account.

If the traveller wants to be signed in, use their normal profile or their own browser. Show them the sign-in page and let them sign in. Never type their password. A signed-in map can show their name, home and saved places, so look for these in every picture. Crop them out, or take that picture signed out.

### When a page needs the traveller

For a "not a robot" check, for example, show them the tab. Say exactly what to do and where to stop, then wait. Look at the page again before you go on. Reject optional cookies yourself.

### Open a window yourself

Start Chrome or Playwright's Chromium in the background and leave it running:

```sh
"PATH_TO_BROWSER" --remote-debugging-port=9333 --user-data-dir="$PWD/.browser" \
  --no-first-run --window-size=1300,740 about:blank
```

For each step, connect to it with Playwright's `connectOverCDP('http://127.0.0.1:9333')` (`connect_over_cdp` in Python). The window stays open in between, so the traveller can follow along or sign in. Google may refuse a sign-in here. If it does, use their own browser.

`.browser` is a separate profile that remembers the sign-in. Run this from the kit's folder, never from the planner folder, which gets published. Close the window when you finish, because other programs on the computer can control it while it is open.

## Choose the map

| Who will open the planner | Use |
| --- | --- |
| Only the traveller and people they share it with | The map app they use on the trip, usually Google Maps. |
| Anyone: a public link, a website, a public repository | A map with open data. Google's terms limit republishing its maps. |

Two maps with open data:

- [Transitous](https://api.transitous.org/) for trains, buses and walks. It draws only the route you choose. Some cities are missing bus or metro lines, and it allows only a short walk to the first stop. Names are in the local language.
- [openstreetmap.org](https://www.openstreetmap.org/directions) for driving, cycling and walking. Drive times leave out traffic.

If neither has the ride you planned, choose a different ride or send readers to the directions button. Always keep the credit that the map prints in its corner. If a private planner becomes public later, take its pictures again from open data.

Where Google Maps is weak, use the local map, such as Amap in mainland China. Ferries, cable cars and rural buses may need the operator's own map.

## Take them

1. List the journeys. Each one comes with a link that opens its directions at the right hour:

   ```sh
   .venv/bin/python scripts/route_shots.py PLANNER_FOLDER list
   .venv/bin/python scripts/route_shots.py PLANNER_FOLDER list --service transitous
   ```

   Timetables often come out only a few months ahead. If the trip is later than that, add `--weeks-earlier 12` or similar. The links then use the same weekday and hour on an earlier date. Say so in `planner.notes`.
2. Make the window about 1300 by 600 pixels, so the map beside the directions is about 800 by 600. Use double resolution if you can, or the names will be hard to read on a phone.
3. Open a link and wait for the options. Choose the one that matches the plan. It is often not the first: look for the right line, and for an express over a local train.
4. Open its details. Note the time, the distance or the lines, and check the direction of travel.
5. Check that the start, the end and the whole route are on the map. If one is cut off, zoom out once. Wait until the streets are drawn: they can appear several seconds after the route. A line on a blank background is not a picture of the route.
6. Hide the directions panel and the map's buttons, but leave the map, its logo and its credit. See the notes below.
7. Take the screenshot and **look at it before you file it**. Is it this journey, in this direction, by this line? Is every part loaded? Is there anything private in it?
8. File it. `--crop` is the part to keep, in the screenshot's own pixels: left, top, width, height.

   ```sh
   .venv/bin/python scripts/route_shots.py PLANNER_FOLDER add "route:guesthouse>fushimi" shot.png \
     --crop 992,0,1608,1200 --service "Google Maps" --duration "18 min" --lines "JR Nara Line"
   ```

9. Run `list` again until no journey is missing, then `check_trip.py`. It warns when the map's time is more than four minutes longer than the slot. The page shows the same warning in red. Give the journey more time, or explain the difference in a leg's `note`.

If your browser saves only small screenshots, record the tab for a few seconds and take a frame from the video. One recording can cover several journeys.

## Notes on each map

These worked in December 2026. The sites change, so check the result.

- **Google Maps.** The options are `[data-trip-index]`. It also draws other routes in a pale colour; the chosen one is bold with a dark time label. A name can match the wrong place: "1 min" for a ten-minute walk is a sign. Use coordinates then. This style hides everything but the map, the logo and the credit:

  ```css
  body * { visibility: hidden !important }
  [role=application], [role=application] *, canvas, [role=contentinfo], [role=contentinfo] *, img.J6jgHf { visibility: visible !important }
  ```

- **Transitous.** Use light mode. Hide `.maplibregl-ctrl-top-left`, `.maplibregl-ctrl-top-right` and `.maplibregl-ctrl-bottom-left`.
- **openstreetmap.org.** Hide `#map .leaflet-control:not(.leaflet-control-attribution)`. The site blocks added `<style>` tags, so add the rule from a script with `new CSSStyleSheet()` and `document.adoptedStyleSheets`. Check that both pins are there; the start pin is sometimes missing. If the car route ends on a footpath, add the real drop-off point as a place, and walk from there.
