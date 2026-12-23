# Update the itinerary and the planner

Plans change. Update the doc first and then the planner, so they never disagree. Use this when the traveller books something, changes a stop, sends notes, or asks you to check that facts are still right.

## 1. Find out what changed

1. Read the current doc and the planner's `planner.md` and `data.js`. If the planner files are missing, download them from the published artifact.
2. For new notes or a booking, list the changes as numbered items. For each one, say what it was, what it becomes, and what else it moves.
3. To check facts again, look up opening hours, prices and timetables for the travel dates. Report what is different and where you read it.
4. Raise conflicts as questions. For example, a new arrival time may run past check-in, or a stop may be closed that day.

Show the traveller this list before editing. Go ahead with anything they have already asked for clearly. Wait for an answer on the rest.

## 2. Update the doc

Follow [prompt-itinerary-doc.md](prompt-itinerary-doc.md). Change each fact everywhere it appears: the overview, the options table, the day plan, the bookings and the open decisions. Keep the options that were not chosen. Leave booking references out.

## 3. Update the planner

1. Edit `data.js` to match the doc. Leave `index.html` alone unless the kit's template has a newer version.
2. Follow each change through the day. When a time moves, recheck the journeys on both sides, the meals, the opening hours, and that night's sleep. When a stop is dropped, remove its journeys and join up the gap.
3. Bring the pictures up to date:
   - If places changed, run `draw_maps.py`. It redraws only the overview maps that need it.
   - If journeys changed, run `route_shots.py PLANNER_FOLDER tidy`, then `list`, and take the missing pictures as [map-screenshots.md](map-screenshots.md) says. If a journey keeps its start and end but goes another way or at a very different hour, take its picture again.
   - If a place was removed, run `fetch_photos.py tidy PLANNER_FOLDER` to drop its photos.
4. Run `check_trip.py` until there are no errors.
5. Look at every day you changed, in a browser, at desktop and phone width.

If a change affects the start or end of this base, check the neighbouring planner too.

## 4. Publish the same planner again

Publish to the existing artifact, so the link the traveller saved keeps working. Check first that the live version is the one in `planner.md`. If someone changed it since, compare before you overwrite. Send the changed files, and remove files the page no longer uses. Update the version in `planner.md`.

## 5. Report

Say what changed in the doc and in the planner, what that moved, and what still needs a decision or a booking.
