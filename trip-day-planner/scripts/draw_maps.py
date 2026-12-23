#!/usr/bin/env python3
"""Draw the plain base maps a planner needs. The page puts the pins on top.

Map data comes from OpenFreeMap, which needs no account and allows downloads
of up to 3,000 tiles and 50 MB at a time: https://openfreemap.org/tos/
A planner needs far fewer. Every tile is kept and reused.
"""
import argparse
import functools
import math
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from trip import USER_AGENT, TripError, load_media, load_trip, needed_maps, project, save_media, unproject
from vector_tiles import Tiles

STYLE = 1            # raise this when the drawing changes, so finished maps are drawn again
SOURCE = 'https://tiles.openfreemap.org/planet'
CREDIT = '© OpenMapTiles © OpenStreetMap contributors'
TILE = 256
SIZES = {'stay': (1080, 720), 'day': (1080, 720), 'leg': (660, 440)}
PAD = {'stay': 1.25, 'day': 1.25, 'leg': 1.6}  # small maps need more room around their pins
SMOOTH = 2           # draw this many times larger, then shrink, for smooth edges
SHOWN = 1.7          # the page shows maps smaller than they are drawn, so lines and text start larger

LAND, WATER, INK, HALO = '#f5f3ee', '#a9cde2', '#3d4148', '#ffffff'
AREAS = [  # layer, classes (None for all), colour, smallest zoom
    ('landcover', {'farmland'}, '#f0efe0', 0), ('landcover', {'grass'}, '#dfebd0', 0),
    ('landcover', {'wood'}, '#d2e4c6', 0), ('landcover', {'sand'}, '#f3e9cd', 0), ('landcover', {'ice'}, '#fbfdff', 0),
    ('landuse', {'cemetery', 'pitch', 'stadium', 'zoo', 'theme_park'}, '#dbe8cf', 0),
    ('landuse', {'industrial', 'commercial', 'retail', 'railway', 'school', 'university', 'college', 'hospital'}, '#eeeae4', 0),
    ('park', None, '#cfe5bf', 11), ('water', None, WATER, 0), ('aeroway', None, '#dfdde0', 0), ('building', None, '#e5e0d7', 15),
]
ROADS = {  # class: (width, colour, edge colour, smallest zoom), least important first
    'path': (.7, '#d9cdbb', None, 15.5), 'service': (.9, '#ffffff', '#dcd8d0', 15.3), 'minor': (1.5, '#ffffff', '#d6d1c8', 13.2),
    'tertiary': (2, '#ffffff', '#cfc9bf', 12.2), 'secondary': (2.6, '#fff6d9', '#d8c99c', 11), 'primary': (3, '#ffeab5', '#d9bf80', 9.5),
    'trunk': (3.3, '#ffdc9c', '#d3ab68', 7), 'motorway': (3.5, '#fbc98a', '#cd9a58', 5),
}
FONTS = ('Arial.ttf', 'arial.ttf', 'DejaVuSans.ttf', 'LiberationSans-Regular.ttf', 'NotoSans-Regular.ttf')


def frame(points, size, pad, max_zoom=17):
    """Zoom and top-left pixel of a size-shaped window around the points."""
    xs, ys = zip(*(project(p) for p in points))
    width, height = size
    wide, high = (max(xs)-min(xs))*TILE*pad/width, (max(ys)-min(ys))*TILE*pad/height
    need = max(wide, high)
    zoom = min(max_zoom, round(-math.log2(need) - .005, 2)) if need else max_zoom
    world = TILE * 2**zoom
    return zoom, round((min(xs)+max(xs))/2*world - width/2), round((min(ys)+max(ys))/2*world - height/2)


def bounds(zoom, left, top, size):
    """[south, west, north, east] of the window, which is how the page places pins."""
    world = TILE * 2**zoom
    north, west = unproject(left/world, top/world)
    south, east = unproject((left+size[0])/world, (top+size[1])/world)
    return [round(v, 6) for v in (south, west, north, east)]


def load_font(path=None):
    """A function giving the font at a size, and whether it has accented letters."""
    for name in (path,) if path else FONTS:
        try:
            ImageFont.truetype(name, 12)
            return functools.lru_cache(None)(lambda size: ImageFont.truetype(name, size)), True
        except OSError:
            if path:
                raise TripError(f'Cannot read the font {path}')
    return functools.lru_cache(None)(lambda size: ImageFont.load_default(size)), False


class Map:
    def __init__(self, tiles, zoom, left, top, size, points=(), font=None):
        self.zoom, self.size = zoom - math.log2(SHOWN), size
        self.font, self.accents = font or load_font()
        self.image = Image.new('RGB', (size[0]*SMOOTH, size[1]*SMOOTH), LAND)
        self.layers, self.taken = {}, []
        level = min(14, max(0, round(self.zoom - .7)))
        count, world = 2**level, TILE * 2**zoom
        side = world/count
        for x in range(math.floor(left/side), math.ceil((left+size[0])/side)):
            for y in range(max(0, math.floor(top/side)), min(count, math.ceil((top+size[1])/side))):
                for name, features in tiles.get(level, x % count, y).items():
                    for shape, tags, parts in features:
                        parts = [[((x+px)*side-left, (y+py)*side-top) for px, py in part] for part in parts]
                        if any(self.visible(part) for part in parts):
                            self.layers.setdefault(name, []).append((shape, tags, parts))
        for lat, lon in points:  # keep names clear of the pins and the credit line
            x, y = project((lat, lon))
            self.taken.append((x*world-left-20, y*world-top-20, x*world-left+20, y*world-top+20))
        self.taken.append((size[0]*.4, size[1]-32, size[0], size[1]))
        self.known = {' ': True}

    def visible(self, part, edge=30):
        xs, ys = zip(*part)
        return min(xs) < self.size[0]+edge and max(xs) > -edge and min(ys) < self.size[1]+edge and max(ys) > -edge

    def readable(self, letter):
        """Whether the font has this letter, rather than an empty box."""
        if letter not in self.known:
            shape = self.font(20).getmask
            self.known[letter] = bytes(shape(letter)) != bytes(shape('\uffff'))
        return self.known[letter]

    def draw(self):
        for layer, classes, colour, smallest in AREAS:
            if not smallest or self.zoom >= smallest:
                self.areas(layer, classes, colour)
        self.lines('waterway', lambda t: t.get('brunnel') != 'tunnel', 2.4 if self.zoom > 13 else 1.2, WATER)
        self.lines('aeroway', lambda t: t.get('class') == 'runway', 5, '#d3d1d6')
        self.lines('transportation', lambda t: t.get('class') == 'ferry', 1, '#6f9fbd', dash=7)
        self.roads()
        self.image = self.image.resize(self.size, Image.Resampling.LANCZOS)
        self.names()
        return self.image

    def areas(self, layer, classes, colour):
        shapes = [parts for shape, tags, parts in self.layers.get(layer, []) if shape == 3 and (not classes or tags.get('class') in classes)]
        if not shapes:
            return
        mask = Image.new('1', self.image.size)
        pen = ImageDraw.Draw(mask)
        for parts in shapes:
            for ring in parts:  # holes run the other way round
                area = sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(ring, ring[1:]))
                if len(ring) > 3:
                    pen.polygon([(x*SMOOTH, y*SMOOTH) for x, y in ring], fill=area > 0)
        self.image.paste(colour, mask=mask)

    def lines(self, layer, wanted, width, colour, dash=0):
        pen, width = ImageDraw.Draw(self.image), max(1, round(width*SHOWN*SMOOTH))
        for shape, tags, parts in self.layers.get(layer, []):
            if shape != 2 or not wanted(tags):
                continue
            for part in parts:
                line = [(x*SMOOTH, y*SMOOTH) for x, y in part]
                for piece in dashes(line, dash*SHOWN*SMOOTH) if dash else [line]:
                    pen.line(piece, fill=colour, width=width, joint='curve')
                    if width > 5 and not dash:
                        for x, y in (piece[0], piece[-1]):
                            pen.ellipse((x-width/2+1, y-width/2+1, x+width/2-1, y+width/2-1), fill=colour)

    def roads(self):
        grow = 1.38**(self.zoom-13)
        shown = [(name, *style) for name, style in ROADS.items() if self.zoom >= style[3]]
        for edges in (True, False):
            for name, width, colour, edge, _ in shown:
                width = max(.6, width*grow)
                if edges and edge and width > 1:
                    self.lines('transportation', lambda t: t.get('class') == name and t.get('brunnel') != 'tunnel', width+1.1, edge)
                elif not edges:
                    self.lines('transportation', lambda t: t.get('class') == name and t.get('brunnel') != 'tunnel', width, colour)
        if self.zoom >= 8:
            main = lambda t: t.get('class') == 'rail' and (not t.get('service') or self.zoom > 15)
            self.lines('transportation', main, 1.5, '#8d8f98')
            self.lines('transportation', main, .7, '#f7f7f8', dash=5)
        if self.zoom >= 11.5:
            self.lines('transportation', lambda t: t.get('class') == 'transit', 1.1, '#a79bc4', dash=4)

    def name(self, tags):
        text = next((tags[k] for k in ('name:en', 'name_en', 'name:latin', 'name_int', 'name') if tags.get(k)), '')
        if not self.accents:
            text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()
        return text.strip() if all(map(self.readable, text)) else ''

    def place(self, text, x, y, size, colour, angle=0, dot=False):
        """Write text around a point unless something is already there."""
        font, edge = self.font(round(size*SHOWN)), round(1.5*SHOWN)
        x0, y0, x1, y1 = font.getbbox(text, stroke_width=edge)
        label = Image.new('RGBA', (math.ceil(x1-x0)+2, math.ceil(y1-y0)+2))
        ImageDraw.Draw(label).text((1-x0, 1-y0), text, font=font, fill=colour, stroke_width=edge, stroke_fill=HALO)
        if angle:
            label = label.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        left, top = round(x-label.width/2), round(y+5*SHOWN if dot else y-label.height/2)
        box = (left-4, top-4, left+label.width+4, top+label.height+4)
        if box[0] < 0 or box[1] < 0 or box[2] > self.size[0] or box[3] > self.size[1]:
            return False
        if any(box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in self.taken):
            return False
        self.taken.append(box)
        if dot:
            r = 2.6*SHOWN
            ImageDraw.Draw(self.image).ellipse((x-r, y-r, x+r, y+r), fill='#ffffff', outline=colour, width=3)
        self.image.paste(label, (left, top), label)
        return True

    def names(self):
        points = []  # (importance, text, x, y, size, colour, dot)
        towns = {'city': (0, 14, 13.2), 'town': (1, 12, 14), 'village': (3, 11, 15), 'suburb': (3, 11, 15.5),
                 'quarter': (5, 10.5, 16), 'neighbourhood': (6, 10, 17)}
        smallest = {'suburb': 11, 'quarter': 13, 'neighbourhood': 14, 'village': 10.5}
        for _, tags, parts in self.layers.get('place', []):
            rank, size, largest = towns.get(tags.get('class'), (9, 0, 0))
            if smallest.get(tags.get('class'), 0) <= self.zoom <= largest:
                points.append((rank + tags.get('rank', 20)/100, self.name(tags), *parts[0][0], size, INK, False))
        for _, tags, parts in self.layers.get('poi', []):
            stop = tags.get('subclass')
            if tags.get('class') == 'railway' and (stop in ('station', 'halt', 'subway') and self.zoom >= 12 or stop == 'tram_stop' and self.zoom >= 15):
                points.append((2 + (stop != 'station') + tags.get('rank', 20)/1000, self.name(tags), *parts[0][0], 10, '#4b4a86', True))
            elif tags.get('class') == 'park' and self.zoom >= 14:
                points.append((7, self.name(tags), *parts[0][0], 10, '#4a7340', False))
        points.sort()
        self.point_names([p for p in points if p[0] < 5], 40)
        self.line_names('waterway', {'river': 0, 'canal': 1}, 11.5, '#3f7fa3', 3)
        self.line_names('transportation_name', {'primary': 13.2, 'trunk': 13.2, 'secondary': 13.5, 'tertiary': 14, 'minor': 15}, 13.2, '#6a6459', 9)
        self.point_names([p for p in points if p[0] >= 5], 6)

    def point_names(self, points, most):
        done = set()
        for _, text, x, y, size, colour, dot in points:
            if len(done) < most and text and text not in done and self.place(text, x, y, size, colour, dot=dot):
                done.add(text)

    def line_names(self, layer, classes, smallest, colour, most):
        found = []
        for shape, tags, parts in self.layers.get(layer, []):
            if shape == 2 and tags.get('class') in classes and self.zoom >= max(smallest, classes[tags['class']]):
                found += [(list(classes).index(tags['class']), -length(part), self.name(tags), part) for part in parts if self.visible(part)]
        done = set()
        for _, _, text, part in sorted(found):
            if len(done) == most:
                break
            if text and text not in done:
                spot = straight(part, self.font(round(9.5*SHOWN)).getlength(text)*1.1)
                if spot and self.place(text, *spot[:2], 9.5, colour, angle=spot[2]):
                    done.add(text)


def length(line):
    return sum(math.dist(a, b) for a, b in zip(line, line[1:]))


def dashes(line, size):
    """Every other stretch of a line, each about size long."""
    out, on, left, piece = [], True, size, [line[0]]
    for a, b in zip(line, line[1:]):
        span, at = math.dist(a, b), 0
        while span - at > left:
            at += left
            point = (a[0]+(b[0]-a[0])*at/span, a[1]+(b[1]-a[1])*at/span)
            if on:
                out.append(piece+[point])
            on, left, piece = not on, size, [point]
        left -= span - at
        piece.append(b)
    return out + ([piece] if on and len(piece) > 1 else [])


def straight(line, need):
    """Middle and angle of the first nearly straight stretch of a line that text of this length fits on."""
    for i, start in enumerate(line):
        run = 0
        for before, end in zip(line[i:], line[i+1:]):
            run += math.dist(before, end)
            reach = math.dist(start, end)
            if reach < run*.985:
                break
            if reach >= need:
                angle = -math.degrees(math.atan2(end[1]-start[1], end[0]-start[0]))
                return (start[0]+end[0])/2, (start[1]+end[1])/2, angle - 180*round(angle/180)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('planner', type=Path, help='folder with data.js')
    parser.add_argument('--source', default=SOURCE, help='TileJSON address of a server with OpenMapTiles data')
    parser.add_argument('--credit', default=CREDIT, help='credit line shown on every map')
    parser.add_argument('--font', help='TrueType font for the names on the map')
    parser.add_argument('--max-tiles', type=int, default=1000, help='most new tiles to fetch in one run (default 1000)')
    parser.add_argument('--dry-run', action='store_true', help='list the maps without fetching anything')
    args = parser.parse_args()

    trip, media = load_trip(args.planner), load_media(args.planner)
    wanted, old = needed_maps(trip), media['maps']
    if args.dry_run:
        for key, ids in wanted.items():
            print(f'{key}: {", ".join(ids)}')
        return
    tiles, font, drawn, kept = Tiles(args.source, USER_AGENT, args.max_tiles), load_font(args.font), 0, 0
    media['maps'] = {k: v for k, v in old.items() if k in wanted}
    try:
        for key, ids in wanted.items():
            kind = key.split(':')[0]
            size, points = SIZES[kind], [trip['places'][k]['ll'] for k in ids]
            zoom, left, top = frame(points, size, PAD[kind])
            src = 'maps/' + key.replace(':', '-').replace('>', '-to-') + '.jpg'
            record = {'src': src, 'w': size[0], 'h': size[1], 'bounds': bounds(zoom, left, top, size), 'credit': args.credit, 'style': STYLE}
            if old.get(key) == record and (args.planner/src).exists():
                kept += 1
                continue
            image = Map(tiles, zoom, left, top, size, points, font).draw()
            (args.planner/'maps').mkdir(exist_ok=True)
            image.save(args.planner/src, quality=82, optimize=True, progressive=True)
            media['maps'][key] = record
            drawn += 1
    finally:
        save_media(args.planner, media)
        used = {m['src'] for m in media['maps'].values()}
        for path in (args.planner/'maps').glob('*.jpg'):
            if f'maps/{path.name}' not in used and any(f'maps/{path.name}' == m.get('src') for m in old.values()):
                path.unlink()
        print(f'{drawn} maps drawn, {kept} unchanged, {tiles.fetched} new tiles fetched ({tiles.bytes/1e6:.1f} MB)')


if __name__ == '__main__':
    try:
        main()
    except (TripError, OSError) as error:
        sys.exit(f'draw_maps: {error}')
