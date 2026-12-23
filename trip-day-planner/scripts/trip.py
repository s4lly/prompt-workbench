"""Shared helpers: read and write planner files, times, and map projection."""
import json
import math
import re
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

USER_AGENT = 'trip-day-planner-kit/1.0'


class TripError(Exception):
    """A problem the reader can fix, reported without a traceback."""


def _load(path, name):
    text = path.read_text(encoding='utf-8')
    match = re.match(r'\s*window\.%s\s*=\s*' % name, text)
    if not match:
        raise TripError(f'{path.name} must start with "window.{name} = {{"')
    body = text[match.end():].rstrip().rstrip(';')
    try:
        return json.loads(body)
    except json.JSONDecodeError as error:
        line = text[:match.end()].count('\n') + error.lineno
        raise TripError(f'{path.name} line {line}: {error.msg}. The object must be strict JSON: '
                        'double quotes, no comments, no trailing commas.')


def load_trip(folder):
    path = Path(folder)/'data.js'
    if not path.exists():
        raise TripError(f'No data.js in {folder}')
    return _load(path, 'TRIP')


def load_media(folder):
    path = Path(folder)/'media.js'
    media = _load(path, 'MEDIA') if path.exists() else {}
    return {'photos': media.get('photos', {}), 'maps': media.get('maps', {})}


def save_media(folder, media):
    text = json.dumps(media, ensure_ascii=False, indent=1, sort_keys=True)
    (Path(folder)/'media.js').write_text(f'window.MEDIA = {text};\n', encoding='utf-8')


def minutes(text):
    """'09:30' -> 570. Hours may pass 24 for items that end the next day."""
    if not isinstance(text, str) or not re.fullmatch(r'\d{2}:[0-5]\d', text):
        raise ValueError(f'{text!r} is not a time like "09:30" or "25:15"')
    return int(text[:2]) * 60 + int(text[3:])


def clock(value):
    return f'{value // 60:02d}:{value % 60:02d}'


def moment(date, value, zone):
    """The instant of a wall-clock minute counted from midnight on date."""
    wall = datetime.fromisoformat(date) + timedelta(minutes=value)
    return wall.replace(tzinfo=ZoneInfo(zone)).timestamp()


def elapsed(date, start, end, zone):
    """Real minutes between two wall-clock times, allowing for clock changes."""
    return round((moment(date, end, zone) - moment(date, start, zone)) / 60)


def metres(a, b):
    """Straight-line distance between two [lat, lon] points."""
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 2 * 6371000 * math.asin(math.sqrt(h))


def project(point):
    """[lat, lon] -> web-map x, y, each from 0 to 1."""
    lat = math.radians(point[0])
    return (point[1]+180)/360, (1 - math.log(math.tan(lat) + 1/math.cos(lat))/math.pi)/2


def unproject(x, y):
    return [math.degrees(math.atan(math.sinh(math.pi*(1-2*y)))), x*360 - 180]


def ends(route):
    return route['legs'][0]['from'], route['legs'][-1]['to']


def routes(trip):
    """Every trip between places, including the skip routes of optional stops."""
    for day in ([trip['prev']] if trip.get('prev') else []) + trip['days']:
        for item in day['items']:
            for route in (item, item.get('skip') or {}):
                if route.get('legs'):
                    yield day, route


def day_places(trip, index):
    """Places pinned on a day's map, in order. Matches dayPlaces() in the page."""
    before = trip['days'][index-1] if index else trip.get('prev')
    items = [(minutes(i['start'])-1440, i) for i in (before or {}).get('items', []) if minutes(i['end']) > 1440]
    items += [(minutes(i['start']), i) for i in trip['days'][index]['items'] if minutes(i['start']) < 1440]
    keys = []
    for _, item in sorted(items, key=lambda pair: pair[0]):
        keys += ends(item) if item.get('legs') else [item['place']] if item.get('place') else []
    places = trip['places']
    return [k for k in dict.fromkeys(keys) if places.get(k, {}).get('ll') and not places[k].get('far')]


def needed_maps(trip):
    """Overview map key -> place ids it must show. Matches the keys the page looks up."""
    maps = {}
    days = [day_places(trip, i) for i in range(len(trip['days']))]
    stay = list(dict.fromkeys(k for day in days for k in day))
    if stay:
        maps['stay'] = stay
    for day, keys in zip(trip['days'], days):
        if keys:
            maps['day:'+day['date']] = keys
    return maps


def travel_mode(legs):
    """What to ask a map app for. Matches travelMode() in the page."""
    modes = {leg['mode'] for leg in legs}
    if modes & {'metro', 'train', 'bus', 'tram', 'ferry', 'cable'}:
        return 'transit'
    return 'drive' if modes & {'taxi', 'car'} else 'bike' if 'bike' in modes else 'walk'


def shown_minutes(text):
    """Minutes in a map's "1 h 5 min". Matches mapNote() in the page."""
    number = lambda unit: int((re.search(rf'(\d+)\s*{unit}', text or '') or [0, 0])[1])
    return number('h')*60 + number('min')


def needed_routes(trip):
    """Picture key -> the first journey that uses it. Matches routeKey() in the page."""
    found = {}
    for day, route in routes(trip):
        first, last = ends(route)
        if first != last or route.get('map'):
            key = route.get('map') or f'route:{first}>{last}'
            found.setdefault(key, {'date': day['date'], 'start': route['start'], 'ends': (first, last), 'legs': route['legs']})
    return found
