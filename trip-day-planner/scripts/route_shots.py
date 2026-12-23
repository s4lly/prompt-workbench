#!/usr/bin/env python3
"""List the journeys that need a route picture, and file each screenshot under its journey.

  route_shots.py trips/kyoto list
  route_shots.py trips/kyoto list --service transitous --weeks-earlier 12 --all
  route_shots.py trips/kyoto tidy
  route_shots.py trips/kyoto add "route:hotel>castle" ~/shot.png --crop 992,0,1608,1200 --duration "24 min"

See map-screenshots.md for how to take the pictures.
"""
import argparse
import calendar
import re
import sys
from datetime import date as Date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, urlencode

from PIL import Image

from trip import TripError, load_media, load_trip, minutes, moment, needed_routes, save_media, travel_mode

WIDEST = 1200
SERVICES = {'google': 'Google Maps', 'transitous': 'Transitous', 'osm': 'OpenStreetMap'}


RIDES = {'bus': 0, 'metro': 1, 'train': 2, 'tram': 3}


def google(start, end, mode, day, at, zone, rides):
    """The hour is the local clock time counted as if it were UTC. The planned kinds of ride are only a preference."""
    spot = lambda p: quote(p.get('search') or ','.join(map(str, p['ll'])))
    kind = {'transit': 3, 'walk': 2, 'bike': 1, 'drive': 0}[mode]
    when = calendar.timegm((datetime.fromisoformat(day) + timedelta(minutes=at)).timetuple())
    options = [f'!5e{RIDES[r]}' for r in sorted(rides & RIDES.keys())] if mode == 'transit' else []
    options += ['!6e0', '!7e2', f'!8j{when}']
    n = len(options)
    data = f'!4m{n+3}!4m{n+2}!2m{n}{"".join(options)}!3e{kind}' if mode in ('transit', 'drive') else f'!4m2!4m1!3e{kind}'
    return f'https://www.google.com/maps/dir/{spot(start)}/{spot(end)}/data={data}?hl=en'


def transitous(start, end, mode, day, at, zone, rides):
    when = datetime.fromtimestamp(moment(day, at, zone), timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    query = {'fromPlace': ','.join(map(str, start['ll'])), 'fromName': start['name'],
             'toPlace': ','.join(map(str, end['ll'])), 'toName': end['name'], 'time': when, 'language': 'en'}
    if mode != 'transit':
        query |= {'transitModes': '', 'directModes': {'walk': 'WALK', 'bike': 'BIKE', 'drive': 'CAR'}[mode], 'maxDirectTime': 7200}
    return 'https://api.transitous.org/?' + urlencode(query, quote_via=quote)


def osm(start, end, mode, day, at, zone, rides):
    if mode == 'transit':
        return None
    engine = {'walk': 'foot', 'bike': 'bike', 'drive': 'car'}[mode]
    points = ';'.join(','.join(map(str, p['ll'])) for p in (start, end))
    return f'https://www.openstreetmap.org/directions?engine=fossgis_osrm_{engine}&route={quote(points)}'


def link(trip, journey, service, weeks=0):
    """An address that opens the journey's directions, at the hour it happens."""
    start, end = (trip['places'][k] for k in journey['ends'])
    if not start.get('ll') or not end.get('ll'):
        return None
    day = (Date.fromisoformat(journey['date']) - timedelta(weeks=weeks)).isoformat()
    return {'google': google, 'transitous': transitous, 'osm': osm}[service](
        start, end, travel_mode(journey['legs']), day, minutes(journey['start']), trip['planner']['zone'],
        {leg['mode'] for leg in journey['legs']})


def show(trip, media, folder, args):
    journeys, missing = needed_routes(trip), 0
    for key, journey in journeys.items():
        done = key in media['maps'] and (folder/media['maps'][key].get('src', '')).is_file() or key in (trip.get('maps') or {})
        missing += not done
        if done and not args.all:
            continue
        start, end = (trip['places'][k]['name'] for k in journey['ends'])
        lines = trip.get('lines') or {}
        ride = ' + '.join(lines.get(leg.get('line'), {}).get('name') or leg.get('line') or leg['mode'] for leg in journey['legs'])
        print(f'{key}{"  (has a picture)" if done else ""}\n  {journey["date"]} {journey["start"]}  {start} to {end}  [{ride}]')
        print('  ' + (link(trip, journey, args.service, args.weeks_earlier) or f'No link: {SERVICES[args.service]} cannot do this one'))
    print(f'{len(journeys)} journeys, {missing} without a picture')


def add(trip, media, folder, args):
    if args.key not in needed_routes(trip):
        raise TripError(f'{args.key} is not a journey in data.js. Run "list --all" to see the keys.')
    with Image.open(args.image) as source:
        image = source.convert('RGB')
    if args.crop:
        try:
            x, y, w, h = map(int, args.crop.split(','))
        except ValueError:
            raise TripError('--crop needs four whole numbers: left,top,width,height')
        if min(x, y) < 0 or min(w, h) < 1 or x+w > image.width or y+h > image.height:
            raise TripError(f'--crop does not fit in the picture, which is {image.width}x{image.height}')
        image = image.crop((x, y, x+w, y+h))
    if image.width > WIDEST:
        image = image.resize((WIDEST, round(image.height*WIDEST/image.width)), Image.LANCZOS)
    src = 'shots/' + re.sub(r'[^\w-]+', '-', args.key.replace('>', '-to-')) + '.jpg'
    (folder/'shots').mkdir(exist_ok=True)
    image.save(folder/src, quality=84, optimize=True, progressive=True)
    record = {'src': src, 'w': image.width, 'h': image.height, 'service': args.service, 'checked': args.checked}
    record.update({k: getattr(args, k) for k in ('duration', 'distance', 'lines', 'credit') if getattr(args, k)})
    media['maps'][args.key] = record
    save_media(folder, media)
    print(f'{args.key}: {src}, {image.width}x{image.height}, {(folder/src).stat().st_size//1024} KB')


def tidy(trip, media, folder, args):
    journeys = needed_routes(trip)
    for key in [k for k in media['maps'] if k.startswith('route:') and k not in journeys]:
        (folder/media['maps'].pop(key)['src']).unlink(missing_ok=True)
        print(f'{key}: removed')
    save_media(folder, media)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('planner', type=Path, help='folder with data.js')
    commands = parser.add_subparsers(dest='command', required=True)
    lister = commands.add_parser('list', help='journeys without a picture, each with a link to its directions')
    lister.add_argument('--service', choices=SERVICES, default='google', help='map to link to (default google)')
    lister.add_argument('--weeks-earlier', type=int, default=0, metavar='N',
                        help='link to the same weekday N weeks earlier, for when the timetable is not out yet')
    lister.add_argument('--all', action='store_true', help='include journeys that already have a picture')
    adder = commands.add_parser('add', help='file one screenshot')
    adder.add_argument('key', help='from the list, such as "route:hotel>castle"')
    adder.add_argument('image', type=Path)
    adder.add_argument('--crop', help='part to keep, in pixels: left,top,width,height')
    adder.add_argument('--service', default='Google Maps', help='name of the map, shown under the picture')
    adder.add_argument('--duration', help='the time it shows, such as "1 h 5 min"')
    adder.add_argument('--distance', help='such as "650 m"')
    adder.add_argument('--lines', help='the lines it uses')
    adder.add_argument('--credit', help='credit to print, when the picture does not already carry it')
    adder.add_argument('--checked', default=Date.today().isoformat(), help='date you looked it up (default today)')
    commands.add_parser('tidy', help='remove pictures of journeys that are no longer in the plan')
    args = parser.parse_args()

    trip, media = load_trip(args.planner), load_media(args.planner)
    {'list': show, 'add': add, 'tidy': tidy}[args.command](trip, media, args.planner, args)


if __name__ == '__main__':
    try:
        main()
    except (TripError, OSError) as error:
        sys.exit(f'route_shots: {error}')
