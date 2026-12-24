#!/usr/bin/env python3
"""Check a planner folder before publishing it. Needs only Python 3.9 or later.

Errors must be fixed. Warnings need a look: fix each one or be able to say why it is right.
"""
import argparse
import re
import sys
from datetime import date as Date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from trip import TripError, clock, elapsed, ends, load_media, load_trip, metres, minutes, needed_maps, needed_routes, routes, shown_minutes

TEMPLATE = Path(__file__).resolve().parent.parent/'templates'/'planner'/'index.html'
KINDS = {'food', 'visit', 'stay', 'airport', 'flight', 'train', 'travel', 'free', 'away', 'sleep'}
MODES = {'walk', 'taxi', 'car', 'bus', 'metro', 'train', 'tram', 'ferry', 'cable', 'bike'}
APPS = {'google', 'apple', 'osm', 'amap'}
STATUSES = {'booked', 'to book', 'idea'}
WEEKDAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

# object: (required fields, optional fields). Anything else is a typo the page would silently ignore.
FIELDS = {
    'trip': ('planner places days', 'prev lines photos maps'),
    'planner': ('title zone', 'localTitle localLang summary zoneLabel clocks calls sleepTarget accent mapApp links notes'),
    'clock': ('zone label', 'short'),
    'calls': ('zone label from to', ''),
    'mapApp': ('label pin route', ''),
    'plannerLink': ('to label', 'url'),
    'place': ('name', 'local search ll approx far priority photos hours open price address lines facts menu notes room'),
    'open': ('', 'from to lastEntry closed closedDates'),
    'line': ('name color', ''),
    'day': ('date title items', 'note'),
    'item': ('kind start end title', 'sub place status optional facts cost link alternatives note steps legs map skip options'),
    'skip': ('title start end legs', 'sub cost map'),
    'leg': ('mode from to min', 'line note'),
    'option': ('label start end', 'note'),
    'link': ('url label', ''),
    'photo': ('src by license page', 'alt w h'),
    'map': ('src', 'service duration distance lines checked bounds w h credit style'),
}
PRIVATE = [
    (re.compile(r'[\w.+-]+@[\w-]+\.[a-z]{2,}', re.I), 'an email address'),
    (re.compile(r'\b(?:PNR|PIN|confirmation|booking|reservation|reference|ticket|order|passport|visa|e-?ticket)\b'
                r'(?:\s+(?:no|number|code|ref|reference|id))?\.?\s*(?:is|:|#)?\s*(?=[A-Z0-9-]*\d)[A-Z0-9-]{4,}\b(?!\s*(?:yen|usd|eur|min))', re.I),
     'a booking, ticket or document number'),
    (re.compile(r'\b(?:door|gate|lock|access|entry)\s*(?:code|pin)\s*(?:is|:|#)?\s*\d{3,}', re.I), 'an access code'),
    (re.compile(r'\b(?:\d[ -]?){13,16}\b'), 'a card number'),
]


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, text):
        self.errors.append(f'{where}: {text}')

    def warn(self, where, text):
        self.warnings.append(f'{where}: {text}')


def fields(report, where, kind, value):
    """Report missing and unknown fields. Returns False when value is unusable."""
    if not isinstance(value, dict):
        report.error(where, f'expected an object for {kind}')
        return False
    required, optional = (set(f.split()) for f in FIELDS[kind])
    for name in sorted(required - value.keys()):
        report.error(where, f'{kind} needs "{name}"')
    for name in sorted(value.keys() - required - optional):
        report.error(where, f'unknown {kind} field "{name}"')
    return required <= value.keys()


def valid_zone(report, where, name):
    try:
        ZoneInfo(name)
        return True
    except Exception:
        report.error(where, f'{name!r} is not a time zone name such as "Europe/Madrid"')
        return False


def contrast_with_white(color):
    channels = [int(color[i:i+2], 16)/255 for i in (1, 3, 5)]
    r, g, b = (c/12.92 if c <= .03928 else ((c+.055)/1.055)**2.4 for c in channels)
    return 1.05/(.2126*r + .7152*g + .0722*b + .05)


def is_color(value):
    return isinstance(value, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', value)


def web_link(report, where, url):
    if not str(url).startswith('https://'):
        report.error(where, f'link {url!r} must start with https://')


def check_settings(report, trip):
    planner = trip['planner']
    if not fields(report, 'planner', 'planner', planner) or not valid_zone(report, 'planner', planner['zone']):
        return False
    for item in planner.get('clocks', []):
        if fields(report, 'planner clocks', 'clock', item):
            valid_zone(report, 'planner clocks', item['zone'])
    if planner.get('calls') and fields(report, 'planner calls', 'calls', planner['calls']):
        valid_zone(report, 'planner calls', planner['calls']['zone'])
        for name in ('from', 'to'):
            try:
                minutes(planner['calls'][name])
            except ValueError as error:
                report.error('planner calls', str(error))
    app = planner.get('mapApp', 'google')
    if isinstance(app, dict):
        fields(report, 'planner mapApp', 'mapApp', app)
        for name in ('pin', 'route'):
            web_link(report, f'planner mapApp {name}', app.get(name))
    elif app not in APPS:
        report.error('planner', f'mapApp {app!r} is not one of {", ".join(sorted(APPS))} or an object')
    accent = planner.get('accent', '#1f5f8b')
    if not is_color(accent):
        report.error('planner', f'accent {accent!r} must look like #1f5f8b')
    elif contrast_with_white(accent) < 4.5:
        report.error('planner', f'accent {accent} is too light for white text; choose a darker colour')
    target = planner.get('sleepTarget', 0)
    if target and not (isinstance(target, int) and 240 <= target <= 720):
        report.error('planner', 'sleepTarget is minutes from 240 to 720, or 0 to turn it off')
    for link in planner.get('links', []):
        if fields(report, 'planner links', 'plannerLink', link):
            if link['to'] not in ('prev', 'next'):
                report.error('planner links', '"to" must be "prev" or "next"')
            if link.get('url'):
                web_link(report, 'planner links', link['url'])
            else:
                report.warn('planner links', f"{link['label']} has no address yet")
    for key, line in trip.get('lines', {}).items():
        if fields(report, f'line {key}', 'line', line) and not is_color(line['color']):
            report.error(f'line {key}', 'color must look like #0072bc')
    return True


def check_places(report, trip, photos):
    good = []
    for key, place in trip['places'].items():
        where = f'place {key}'
        if not fields(report, where, 'place', place):
            continue
        if place.get('priority') not in (None, 'high', 'low'):
            report.error(where, 'priority is "high" or "low"')
        for name in place.get('photos', []):
            if name not in photos:
                report.error(where, f'photo {name} is not in media.js')
        for name in place.get('lines', []):
            if name not in trip.get('lines', {}):
                report.error(where, f'line {name} is not in lines')
        hours = place.get('open')
        if hours is not None and fields(report, where, 'open', hours):
            for name in ('from', 'to', 'lastEntry'):
                if name in hours:
                    try:
                        minutes(hours[name])
                    except ValueError as error:
                        report.error(where, f'open {name}: {error}')
                        hours.pop(name)
            for name in hours.get('closed', []):
                if name not in WEEKDAYS:
                    report.error(where, f'closed day {name!r} must be one of {", ".join(WEEKDAYS)}')
        point = place.get('ll')
        if point is None:
            continue
        if not (isinstance(point, list) and len(point) == 2 and all(isinstance(v, (int, float)) for v in point)
                and -85 < point[0] < 85 and -180 <= point[1] <= 180):
            report.error(where, 'll must be [latitude, longitude]')
            place.pop('ll')
        else:
            good.append((key, point))
    if len(good) > 2:
        middle = [sorted(p[i] for _, p in good)[len(good)//2] for i in (0, 1)]
        for key, point in good:
            if metres(middle, point) > 400000:
                report.warn(f'place {key}', 'is over 400 km from the rest; check that ll is [latitude, longitude]')


def check_route(report, where, route, trip, date, zone):
    """Leg minutes, joins and walking speed. Returns True when the legs can be used."""
    places, legs = trip['places'], route['legs']
    if not isinstance(legs, list) or not legs:
        report.error(where, 'legs must list at least one leg')
        return False
    usable = True
    for leg in legs:
        if not fields(report, where, 'leg', leg):
            usable = False
            continue
        if leg['mode'] not in MODES:
            report.error(where, f"mode {leg['mode']!r} is not one of {', '.join(sorted(MODES))}")
        if leg.get('line') and leg['line'] not in trip.get('lines', {}):
            report.error(where, f"line {leg['line']} is not in lines")
        for side in ('from', 'to'):
            if leg[side] not in places:
                report.error(where, f'leg {side} {leg[side]!r} is not in places')
                usable = False
        if not isinstance(leg['min'], int) or leg['min'] < 1:
            report.error(where, 'leg "min" must be a whole number of minutes')
            usable = False
    if not usable:
        return False
    for a, b in zip(legs, legs[1:]):
        if a['to'] != b['from']:
            report.error(where, f"one leg ends at {a['to']} but the next starts at {b['from']}")
    total, slot = sum(leg['min'] for leg in legs), elapsed(date, minutes(route['start']), minutes(route['end']), zone)
    if total != slot:
        report.error(where, f'legs add up to {total} min but the slot is {slot} min')
    for leg in legs:
        a, b = places[leg['from']].get('ll'), places[leg['to']].get('ll')
        if leg['mode'] == 'walk' and a and b and metres(a, b) > leg['min']*100:
            report.warn(where, f"{leg['min']} min is fast for a walk of at least {metres(a, b)/1000:.1f} km")
    if route.get('map') and not route['map'].startswith('route:') and route['map'] not in (trip.get('maps') or {}):
        report.error(where, f"map {route['map']!r} must start with 'route:'")
    return True


def check_open(report, where, item, place, date, start, end):
    hours = place.get('open')
    if not hours:
        return
    weekday = WEEKDAYS[date.weekday()]
    if weekday in hours.get('closed', []) or date.isoformat() in hours.get('closedDates', []):
        report.error(where, f"{place['name']} is closed on {weekday} {date.isoformat()}")
        return
    opens = minutes(hours['from']) if 'from' in hours else None
    closes = minutes(hours['to']) if 'to' in hours else None
    if opens is not None and start < opens:
        report.error(where, f"starts at {clock(start)} but {place['name']} opens at {hours['from']}")
    if closes is not None and end > (closes + 1440 if opens is not None and closes <= opens else closes):
        report.error(where, f"ends at {clock(end)} but {place['name']} closes at {hours['to']}")
    if 'lastEntry' in hours and start > minutes(hours['lastEntry']):
        report.error(where, f"starts at {clock(start)} after last entry at {hours['lastEntry']}")


def check_day(report, trip, day, carry, position, is_last, is_prev):
    """Check one day. Returns when its last item ends (counted from the next midnight) and where it leaves the traveller."""
    places, zone = trip['places'], trip['planner']['zone']
    target = trip['planner'].get('sleepTarget', 0)
    if not fields(report, f"day {day.get('date', '?')}", 'day', day):
        return 0, position
    try:
        date = Date.fromisoformat(day['date'])
    except ValueError:
        report.error(f"day {day['date']}", 'date must look like 2027-04-08')
        return 0, position
    label, last_end, nights = f'{WEEKDAYS[date.weekday()]} {date.day}', carry, 0
    for item in day['items']:
        where = f"{label} \"{item.get('title', '?') if isinstance(item, dict) else item}\""
        if not fields(report, where, 'item', item):
            continue
        try:
            start, end = minutes(item['start']), minutes(item['end'])
        except ValueError as error:
            report.error(where, str(error))
            continue
        kind, place = item['kind'], None
        if kind not in KINDS:
            report.error(where, f'kind {kind!r} is not one of {", ".join(sorted(KINDS))}')
        if end <= start:
            report.error(where, 'ends before it starts; past midnight, write 25:30 for 01:30')
            continue
        if start < last_end:
            report.error(where, f'starts at {clock(start)} before the previous item ends at {clock(last_end)}')
        last_end = max(last_end, end)
        if item.get('status') not in (None, *STATUSES):
            report.error(where, f'status is one of {", ".join(sorted(STATUSES))}')
        if item.get('link') and fields(report, where, 'link', item['link']):
            web_link(report, where, item['link']['url'])
        if item.get('place') is not None:
            place = places.get(item['place'])
            if not place:
                report.error(where, f"place {item['place']!r} is not in places")
        if kind in ('food', 'visit') and place and place.get('name'):
            check_open(report, where, item, place, date, start, end)
        if kind in ('train', 'flight') and end % 1440 == 0:
            report.warn(where, 'ends exactly at midnight. End it on arrival and use an "away" item for the rest of the day')
        if item.get('steps') and sum(s[1] for s in item['steps']) > end-start:
            report.error(where, 'steps take longer than the slot')

        if kind == 'travel' and not item.get('legs'):
            report.error(where, 'travel items need legs')
        elif item.get('legs') and kind not in ('travel', 'train', 'flight'):
            report.error(where, 'only travel, train and flight items have legs')
        elif item.get('legs'):
            if not check_route(report, where, item, trip, day['date'], zone):
                position = None
                continue
            first, last = ends(item)
            join(report, where, places, position, first)
            position = last
            if item.get('skip') and fields(report, f'{where} skip route', 'skip', item['skip']):
                try:
                    minutes(item['skip']['start']), minutes(item['skip']['end'])
                    check_route(report, f'{where} skip route', item['skip'], trip, day['date'], zone)
                except ValueError as error:
                    report.error(f'{where} skip route', str(error))
        elif place and place.get('name'):
            join(report, where, places, position, item['place'])
            position = item['place']
        if kind == 'away' or kind in ('train', 'flight') and not item.get('legs'):
            position = None
        if kind == 'sleep':
            nights += 1
            slept = elapsed(day['date'], start, end, zone)
            if target and slept < target and not is_prev:
                report.warn(where, f'{slept} min of sleep is {target-slept} min under the target')
            for option in item.get('options', []):
                if fields(report, where, 'option', option):
                    try:
                        minutes(option['start']), minutes(option['end'])
                    except ValueError as error:
                        report.error(where, str(error))
    if nights > 1:
        report.warn(label, 'has more than one sleep item')
    if not nights and not is_last and not is_prev:
        report.warn(label, 'has no sleep item')
    return max(0, last_end-1440), position


def join(report, where, places, position, here):
    """Warn when the plan jumps between places with no travel in between."""
    if position is None or position == here:
        return
    a, b = places.get(position, {}).get('ll'), places.get(here, {}).get('ll')
    if a and b and metres(a, b) > 250:
        report.warn(where, f"starts at {places[here]['name']}, but the plan was last at {places[position]['name']}. Add the travel")


def check_days(report, trip):
    days = trip['days']
    if not days:
        report.error('days', 'the planner has no days')
        return
    carry, position = 0, None
    if trip.get('prev'):
        carry, position = check_day(report, trip, trip['prev'], 0, None, False, True)
    for number, day in enumerate(days):
        carry, position = check_day(report, trip, day, carry, position, number == len(days)-1, False)
    dates = [d.get('date') for d in ([trip['prev']] if trip.get('prev') else []) + days]
    for a, b in zip(dates, dates[1:]):
        try:
            if Date.fromisoformat(a) + timedelta(days=1) != Date.fromisoformat(b):
                report.error('days', f'{b} does not follow {a}; list every day in order')
        except (TypeError, ValueError):
            pass


def check_media(report, folder, trip, media):
    photos = {**media['photos'], **(trip.get('photos') or {})}
    maps = {**media['maps'], **(trip.get('maps') or {})}
    for kind, items in (('photo', photos), ('map', maps)):
        for key, item in items.items():
            where = f'{kind} {key}'
            if fields(report, where, kind, item) and not (folder/item['src']).is_file():
                report.error(where, f"{item['src']} is missing")
    used = {name for place in trip['places'].values() if isinstance(place, dict) for name in place.get('photos', [])}
    for key in sorted(set(photos) - used):
        report.warn(f'photo {key}', 'is not used by any place; run fetch_photos.py tidy')
    if report.errors:
        return
    missing = []
    for key, ids in needed_maps(trip).items():
        box = maps.get(key, {}).get('bounds')
        if not box:
            missing.append(key)
            continue
        south, west, north, east = box
        for name in ids:
            lat, lon = trip['places'][name]['ll']
            if not (south < lat < north and west < lon < east):
                report.warn(f'map {key}', f'does not reach {name}; run draw_maps.py again')
    if missing:
        report.warn('maps', f'{len(missing)} not drawn, so the page shows pins on a plain grid ({", ".join(missing[:4])}'
                    f'{", …" if len(missing) > 4 else ""}); run draw_maps.py')
    journeys = needed_routes(trip)
    missing = [key for key in journeys if not maps.get(key, {}).get('src')]
    if missing:
        report.error('directions', f'{len(missing)} of {len(journeys)} journeys have no picture ({", ".join(missing[:4])}'
                    f'{", …" if len(missing) > 4 else ""}); see map-screenshots.md')
    for key in sorted(k for k in media['maps'] if k.startswith('route:') and k not in journeys):
        report.warn(f'map {key}', 'is not used by any journey; run route_shots.py tidy')
    for day, route in routes(trip):
        first, last = ends(route)
        shown = shown_minutes(maps.get(route.get('map') or f'route:{first}>{last}', {}).get('duration'))
        slot = elapsed(day['date'], minutes(route['start']), minutes(route['end']), trip['planner']['zone'])
        if shown > slot+4:
            report.warn(f"{day['date']} {route['start']} {route['title']}", f'the map says {shown} min but the slot is {slot} min')


def check_private(report, value, where='data.js'):
    if isinstance(value, dict):
        for key, inner in value.items():
            check_private(report, inner, f'{where} {key}')
    elif isinstance(value, list):
        for number, inner in enumerate(value):
            check_private(report, inner, f'{where}[{number}]')
    elif isinstance(value, str) and not value.startswith('https://'):
        for pattern, name in PRIVATE:
            match = pattern.search(value)
            if match:
                report.error(where, f'looks like {name}: "{match.group(0).strip()}". Keep it out of the planner')


def check_page(report, folder, template=TEMPLATE):
    path = folder/'index.html'
    if not path.exists():
        report.error('index.html', 'is missing; copy it from templates/planner')
        return
    title = re.compile(r'<title>(.*?)</title>')
    about = re.compile(r'<meta name="claude:search" content="(.*?)">')
    page, original = path.read_text(encoding='utf-8'), template.read_text(encoding='utf-8')
    for pattern, name in ((title, 'title'), (about, 'claude:search description')):
        mine, stock = pattern.search(page), pattern.search(original)
        if not mine:
            report.error('index.html', f'the {name} line is missing')
        elif mine.group(1) == stock.group(1):
            report.error('index.html', f'the {name} still has the template text')
    strip = lambda text: about.sub('', title.sub('', text, 1), 1)
    if strip(page) != strip(original):
        report.warn('index.html', 'differs from the kit template beyond its title and description. Trip details belong in data.js')


def check(folder, template=TEMPLATE):
    folder, report = Path(folder), Report()
    trip, media = load_trip(folder), load_media(folder)
    if not fields(report, 'data.js', 'trip', trip):
        return report
    photos = {**media['photos'], **(trip.get('photos') or {})}
    if check_settings(report, trip):
        check_places(report, trip, photos)
        check_days(report, trip)
        check_media(report, folder, trip, media)
    check_private(report, trip)
    check_page(report, folder, template)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('planner', type=Path, help='folder with index.html, data.js and media.js')
    args = parser.parse_args()
    report = check(args.planner)
    for text in report.errors:
        print('ERROR  ', text)
    for text in report.warnings:
        print('WARNING', text)
    print(f'{len(report.errors)} errors, {len(report.warnings)} warnings')
    sys.exit(1 if report.errors else 0)


if __name__ == '__main__':
    try:
        main()
    except (TripError, OSError) as error:
        sys.exit(f'check_trip: {error}')
