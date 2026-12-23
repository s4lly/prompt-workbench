# Plan a trip in a Claude Doc

Work with the traveller to write their itinerary. The doc is where the trip gets decided, and it is the only source for the day planner built later. Use [templates/itinerary.md](templates/itinerary.md) as the outline.

## Where the itinerary lives

Create a Claude Doc when you have a tool for it. Read that tool's own guide first, then fill the doc one section at a time so the traveller can watch and comment. Without a Claude Docs tool, write `itinerary.md` in the output folder and tell the traveller. Everything below applies to both.

If the traveller already has an itinerary, notes, or a spreadsheet, start from that. Keep their wording and choices, and fit the outline around them.

## Start

1. Read everything the traveller has given you before asking anything.
2. Ask for what is missing in one short message. You need the dates, the places, how they get there and home, and what is already booked. Also ask for the **How we travel** settings in the outline. Accept "not sure" and suggest a default.
3. Create the doc with every section heading in place. Fill in what you know and mark the rest as open.

Do not wait for perfect answers. A draft with labelled guesses is easier to react to than a list of questions.

## Research

- Look up opening hours, closed days, prices, travel times and booking windows for the actual travel dates. Check holidays, seasonal closures and price changes that take effect before the trip.
- Prefer the official page. When only guides or resellers have the answer, or sources disagree, say so next to the fact.
- Record each source with the date you checked it. Timetables and prices change, so mark what must be checked again before booking.
- Write times in the local time of the place where they happen. For a journey across time zones, give both local times and the total duration, then recount the nights.

## Write

- **Keep the choices.** This is a working plan. Keep the options tables, the backups, the reasons and the open questions, even after a pick is made. Do not reduce the doc to a bare schedule.
- **Separate fact from suggestion.** Mark anything the traveller has not chosen as *idea*, anything chosen but unpaid as *to book*, and anything paid as *booked*. Mark estimates and unverified facts in place.
- **Plan each day with real times.** Give every stop a start and an end. Include the time to get there, meals, airport time, luggage storage, check-in, and when they go to bed and get up. Leave slack.
- **Check each day as you write it.** Is every place open then? Does the travel time come from a map or timetable, or is it a guess? Is there enough sleep before an early start?
- **Mark optional stops.** Say what happens if they skip one and which way they go instead.
- **Describe where they sleep.** Private or shared bathroom, shower, heating or cooling, and how late they can check in.

## Keep private things out

Leave out booking references, ticket and passport numbers, door codes, card details, visa paperwork and the full names or home addresses of people. Write "Booked. Reference is in your email." The traveller may want to share the doc, and the planner is built from it. If they ask you to keep a reference in the doc anyway, put it in a tab or file of its own and never copy it to the planner.

## Work through changes together

- When the traveller sends rough notes, first list the changes you understood as a numbered list, with any conflicts or questions. Edit the doc after they confirm. They can answer by number.
- Read the doc again before each round of edits, because they may have changed it. Change only what was asked.
- When an edit affects other parts, such as a new flight time that moves check-in, dinner and a night's sleep, update every one of them and say what moved.
- When facts in the doc disagree with each other, point it out and ask which is right.

## Ready for the planner

The doc is ready when, for each base:

- Every day has a day plan with start and end times, including travel.
- Every stop in a day plan has a row in the things to do, food or stay tables.
- Fixed journeys show local times, and each booking has a status.
- **How we travel** is filled in.
- Anything still open is listed in **Still to decide**. The planner can be built with open items; it marks them.

Read the doc once from top to bottom as a stranger would and fix contradictions. Then give the traveller the link, name the open decisions, and offer the next step, [prompt-day-planner.md](prompt-day-planner.md).
