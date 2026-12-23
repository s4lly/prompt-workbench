#!/usr/bin/env python3
"""Find freely licensed photos on Wikimedia Commons and add them with credit.

  fetch_photos.py search "Fushimi Inari torii"
  fetch_photos.py add PLANNER_FOLDER fushimi-1 "File:Example.jpg" --alt "Rows of red gates"
  fetch_photos.py tidy PLANNER_FOLDER        remove photos that no place uses

Look at each photo before adding it. Search results are not checked for content.
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from trip import USER_AGENT, TripError, load_media, load_trip, save_media

API = 'https://commons.wikimedia.org/w/api.php'
# Licences that allow a planner to be shared, with credit. Non-commercial and no-derivatives versions are left out.
FREE = re.compile(r'(CC0|CC BY(-SA)?( \d\.\d)?( [a-z]{2,3})?|Public domain|PDM.*|No restrictions)', re.I)


def fetch(url, tries=4):
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(request, timeout=60) as reply:
                return reply.read()
        except urllib.error.HTTPError as error:
            if error.code not in (429, 503) or attempt == tries-1:
                raise
            time.sleep(int(error.headers.get('Retry-After') or 5) if (error.headers.get('Retry-After') or '5').isdigit() else 5)


def plain(text):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', text or ''))).strip()


def is_free(license_name):
    return bool(FREE.fullmatch(license_name.strip()))


def describe(page):
    info = page['imageinfo'][0]
    meta = info.get('extmetadata', {})
    value = lambda key: plain(meta.get(key, {}).get('value', ''))
    return {'title': page['title'], 'w': info.get('thumbwidth', info['width']), 'h': info.get('thumbheight', info['height']),
            'url': info.get('thumburl', info['url']).split('?')[0], 'page': info['descriptionurl'], 'by': value('Artist')[:60] or 'Unknown author',
            'license': value('LicenseShortName') or 'unknown', 'about': value('ImageDescription')[:110]}


def query(**params):
    params = {'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': 960, **params}
    for wait in (3, 8, None):  # Commons reports being busy inside a normal reply
        reply = json.loads(fetch(API + '?' + urllib.parse.urlencode(params)))
        if 'error' not in reply:
            break
        if wait is None or 'busy' not in reply['error'].get('code', ''):
            raise TripError('Commons says: ' + reply['error'].get('info', 'unknown error'))
        time.sleep(wait)
    pages = reply.get('query', {}).get('pages', {})
    return [describe(p) for p in sorted(pages.values(), key=lambda p: p.get('index', 0)) if p.get('imageinfo')]


def search(words):
    found = [p for p in query(generator='search', gsrsearch=words + ' filetype:bitmap', gsrnamespace=6, gsrlimit=20) if is_free(p['license'])]
    if not found:
        print('No photo with a usable licence. Try fewer or different words.')
    for photo in found:
        print(f"{photo['title']}\n  {photo['w']}x{photo['h']} · {photo['license']} · {photo['by']}\n  {photo['about']}\n  look: {photo['url']}")


def add(folder, key, title, alt):
    if not (folder/'data.js').exists():
        raise TripError(f'No data.js in {folder}')
    if not re.fullmatch(r'[a-z0-9-]+', key):
        raise TripError('Photo keys use lower-case letters, digits and hyphens')
    found = query(titles=title)
    if not found:
        raise TripError(f'Commons has no file called {title}')
    photo = found[0]
    if not is_free(photo['license']):
        raise TripError(f"{title} is \"{photo['license']}\", which this kit does not use")
    src = f'img/{key}.jpg'
    if not urllib.parse.urlparse(photo['url']).path.lower().endswith(('.jpg', '.jpeg')):
        raise TripError('Choose a JPEG photo')
    (folder/'img').mkdir(exist_ok=True)
    (folder/src).write_bytes(fetch(photo['url']))
    media = load_media(folder)
    media['photos'][key] = {'src': src, 'alt': alt, **{k: photo[k] for k in ('w', 'h', 'by', 'license', 'page')}}
    save_media(folder, media)
    print(f"Added {key}: {photo['license']}, {photo['by']}")


def tidy(folder):
    media = load_media(folder)
    used = {key for place in load_trip(folder)['places'].values() for key in place.get('photos', [])}
    for key in sorted(set(media['photos']) - used):
        (folder/media['photos'].pop(key)['src']).unlink(missing_ok=True)
        print(f'Removed {key}')
    save_media(folder, media)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    find = commands.add_parser('search')
    find.add_argument('words')
    put = commands.add_parser('add')
    put.add_argument('planner', type=Path)
    put.add_argument('key')
    put.add_argument('title')
    put.add_argument('--alt', required=True, help='what the photo shows, for people who cannot see it')
    clean = commands.add_parser('tidy')
    clean.add_argument('planner', type=Path)
    args = parser.parse_args()
    if args.command == 'search':
        search(args.words)
    elif args.command == 'tidy':
        tidy(args.planner)
    else:
        add(args.planner, args.key, args.title, args.alt)


if __name__ == '__main__':
    try:
        main()
    except (TripError, OSError) as error:
        sys.exit(f'fetch_photos: {error}')
