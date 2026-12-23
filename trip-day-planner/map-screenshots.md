# Use map app screenshots for journeys

This is optional. By default the planner shows a map with the start, the end and the stops of each journey, plus a button that opens directions in the traveller's map app. A screenshot of the app's own route adds the real line, the transfers and its time estimate. It is worth the effort for confusing journeys, and for places where the traveller will be offline.

## Take them

1. Make a list first: one line per journey with its map key, start, end, mode, and the time of day it happens.
2. Open the route in the map app's website using a browser you are allowed to control, or ask the traveller to take the screenshots on their phone or computer. Set the departure date and time to the real trip when the app allows it.
3. Capture the map and the route. Leave out account names, avatars, saved places, search history and the traveller's home. Name each file after its map key.
4. Compare each picture with your list. Is it the right start, end and mode? Does the whole route show?
5. Save them as JPEG or WebP, about 1200 pixels wide, in the planner's `shots/` folder.

One app may not cover every journey. Ferries, cable cars and rural buses are often missing. Use another app for those and name it in `service`.

## Add them

Put each one in `maps` in `data.js` and set `map` on the journey to its key:

```json
"maps": {
  "kyoto-stn-to-fushimi": {
    "src": "shots/kyoto-stn-to-fushimi.jpg",
    "service": "Google Maps",
    "duration": "14 min",
    "distance": "2.9 km",
    "lines": "JR Nara Line",
    "checked": "2027-02-20"
  }
}
```

The page shows a red note when the app's time is more than four minutes longer than the planned slot. Retime the journey, or explain the difference in the leg's `note`.

## Before sharing

Map companies have their own rules about screenshots. A private planner for your own trip is different from a page anyone can open. Before making the planner public, check the app's terms or remove the `map` fields, which brings back the drawn maps. Keep the credit that the app prints on its map.
