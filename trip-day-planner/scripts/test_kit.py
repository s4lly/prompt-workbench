#!/usr/bin/env python3
"""Tests for the kit. No network and no browser; works on temporary copies of the example."""
import copy
import gzip
import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from PIL import Image, ImageColor, ImageFont

import check_trip
import draw_maps
import fetch_photos
import route_shots
import vector_tiles
from trip import TripError, elapsed, load_media, load_trip, minutes, needed_maps, needed_routes, project, save_media, shown_minutes, unproject

KIT = Path(__file__).resolve().parent.parent
EXAMPLE = KIT/'examples'/'kyoto'


class Planner(unittest.TestCase):
    """Runs the checker on a changed copy of the example."""

    @classmethod
    def setUpClass(cls):
        cls.original = load_trip(EXAMPLE)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)/'kyoto'
        shutil.copytree(EXAMPLE, self.folder)
        self.trip = copy.deepcopy(self.original)

    def item(self, day, title):
        return next(i for i in self.trip['days'][day]['items'] if i['title'] == title)

    def check(self):
        (self.folder/'data.js').write_text('window.TRIP = ' + json.dumps(self.trip) + ';', encoding='utf-8')
        return check_trip.check(self.folder)

    def expect_error(self, text):
        found = self.check().errors
        self.assertTrue(any(text in e for e in found), f'{text!r} not in {found}')

    def expect_warning(self, text):
        found = self.check().warnings
        self.assertTrue(any(text in w for w in found), f'{text!r} not in {found}')


class CheckerTests(Planner):
    def test_example_is_clean(self):
        report = self.check()
        self.assertEqual(report.errors, [])
        self.assertEqual(len(report.warnings), 2, report.warnings)  # Osaka has no address; one short night

    def test_leg_minutes_must_fill_the_slot(self):
        self.item(1, 'To Nijo Castle')['legs'][0]['min'] = 5
        self.expect_error('legs add up to 24 min but the slot is 30 min')

    def test_skip_route_is_checked_too(self):
        self.item(1, 'Walk to Yasaka Shrine')['skip']['legs'][0]['min'] = 1
        self.expect_error('skip route: legs add up to 25 min but the slot is 35 min')

    def test_legs_must_join(self):
        self.item(1, 'To Nijo Castle')['legs'][1]['from'] = 'gojo'
        self.expect_error('one leg ends at shijo but the next starts at gojo')

    def test_walk_that_is_too_fast(self):
        legs = self.item(1, 'To Pontocho')['legs']
        legs[2]['min'], legs[3]['min'] = 13, 3
        self.expect_warning('3 min is fast for a walk')

    def test_closed_weekday(self):
        self.trip['places']['nijo']['open']['closed'] = ['Fri']
        self.expect_error('Nijo Castle is closed on Fri 2027-04-09')

    def test_closed_date(self):
        self.trip['places']['nijo']['open']['closedDates'] = ['2027-04-09']
        self.expect_error('Nijo Castle is closed on Fri 2027-04-09')

    def test_opening_closing_and_last_entry(self):
        for hours, text in (({'from': '13:00'}, 'opens at 13:00'), ({'to': '14:00'}, 'closes at 14:00'), ({'lastEntry': '12:30'}, 'after last entry at 12:30')):
            with self.subTest(hours):
                self.trip['places']['nijo']['open'] = hours
                self.expect_error(text)

    def test_open_past_midnight(self):
        self.trip['places']['pontocho']['open'] = {'from': '17:00', 'to': '02:00'}
        self.assertEqual(self.check().errors, [])

    def test_overlap(self):
        self.item(1, 'Nijo Castle')['end'] = '14:50'
        self.expect_error('"Back to the guesthouse": starts at 14:40 before the previous item ends at 14:50')

    def test_overlap_with_the_night_before(self):
        self.item(0, 'Sleep')['end'] = '31:00'
        self.expect_error('"Get ready": starts at 06:30 before the previous item ends at 07:00')

    def test_train_that_runs_to_midnight(self):
        self.trip['days'][3]['items'].pop()
        self.item(3, 'Special Rapid to Osaka').update(end='24:00')
        self.item(3, 'Special Rapid to Osaka')['legs'][0]['min'] = 855
        self.expect_warning('ends exactly at midnight')

    def test_missing_travel(self):
        self.trip['days'][1]['items'].remove(self.item(1, 'To Nijo Castle'))
        self.expect_warning('starts at Nijo Castle, but the plan was last at Nishiki Market')

    def test_short_night_and_missing_night(self):
        self.expect_warning('30 min under the target')
        self.trip['days'][1]['items'].pop()
        self.expect_warning('Fri 9: has no sleep item')

    def test_days_in_order(self):
        del self.trip['days'][1]
        self.expect_error('2027-04-10 does not follow 2027-04-08')

    def test_unknown_names(self):
        self.item(0, 'Check in')['staus'] = 'booked'
        self.item(1, 'Nijo Castle')['place'] = 'nijo-castle'
        self.item(1, 'To Pontocho')['legs'][0]['mode'] = 'hover'
        self.trip['planner']['zone'] = 'Asia/Kyoto'
        errors = '\n'.join(self.check().errors)
        self.assertIn("'Asia/Kyoto' is not a time zone name", errors)
        self.trip['planner']['zone'] = 'Asia/Tokyo'
        errors = '\n'.join(self.check().errors)
        for text in ('unknown item field "staus"', "'nijo-castle' is not in places", "mode 'hover' is not one of"):
            self.assertIn(text, errors)

    def test_swapped_coordinates(self):
        self.trip['places']['nijo']['ll'].reverse()
        self.expect_error('ll must be [latitude, longitude]')

    def test_pale_accent(self):
        self.trip['planner']['accent'] = '#ffd34d'
        self.expect_error('too light for white text')

    def test_private_details(self):
        for text in ('Booking number is KX48213', 'PNR: 8XK2PQ', 'Write to host@example.com', 'Door code 4821', 'Passport no. 123456789', 'Card 4111 1111 1111 1111'):
            with self.subTest(text):
                self.item(0, 'Check in')['note'] = text
                self.expect_error('Keep it out of the planner')

    def test_ordinary_text_is_not_private(self):
        for text in ('Booking opens 2027-03-09', 'Ticket 1,300 yen', 'Order at the counter by 21:30', 'Booked. Reference is in your email', 'Call +81 75 371 0000'):
            with self.subTest(text):
                self.item(0, 'Check in')['note'] = text
                self.assertEqual(self.check().errors, [])

    def test_page_must_match_the_template(self):
        page = self.folder/'index.html'
        page.write_text(page.read_text(encoding='utf-8').replace('Day by day', 'Our days'), encoding='utf-8')
        self.expect_warning('differs from the kit template')
        shutil.copy(KIT/'templates'/'planner'/'index.html', page)
        self.expect_error('the title still has the template text')

    def test_missing_files(self):
        (self.folder/'img'/'nijo-1.jpg').unlink()
        self.expect_error('img/nijo-1.jpg is missing')

    def test_moved_place_needs_a_new_map(self):
        self.trip['places']['nijo']['ll'] = [35.2, 135.7475]
        self.expect_warning('does not reach nijo; run draw_maps.py again')

    def test_only_route_pictures_are_required(self):
        (self.folder/'media.js').unlink()
        for place in self.trip['places'].values():
            place.pop('photos', None)
        report = self.check()
        self.assertEqual(len(report.errors), 1, report.errors)
        self.assertIn('22 of 22 journeys have no picture', report.errors[0])
        self.assertTrue(any('pins on a plain grid' in w for w in report.warnings))

    def test_broken_json_names_the_line(self):
        (self.folder/'data.js').write_text('window.TRIP = {\n"planner": {},\n}', encoding='utf-8')
        with self.assertRaisesRegex(TripError, 'data.js line 3'):
            check_trip.check(self.folder)


    def test_tidy_removes_only_unused_photos(self):
        self.trip['places']['railway'].pop('photos')
        self.expect_warning('photo railway-1: is not used by any place')
        fetch_photos.tidy(self.folder)
        self.assertFalse((self.folder/'img'/'railway-1.jpg').exists())
        self.assertTrue((self.folder/'img'/'nijo-1.jpg').exists())
        self.assertEqual(self.check().errors, [])


class TemplateTests(unittest.TestCase):
    def test_starter_data_only_needs_a_page_title(self):
        with tempfile.TemporaryDirectory() as temp:
            shutil.copytree(KIT/'templates'/'planner', Path(temp)/'new')
            report = check_trip.check(Path(temp)/'new')
        self.assertTrue(all('template text' in e for e in report.errors), report.errors)


class TimeTests(unittest.TestCase):
    def test_minutes(self):
        self.assertEqual(minutes('25:30'), 1530)
        for bad in ('9:30', '09:60', '0930', None):
            with self.assertRaises(ValueError):
                minutes(bad)

    def test_nights_with_a_clock_change(self):
        night = (minutes('23:00'), minutes('31:00'))
        self.assertEqual(elapsed('2027-04-09', *night, 'Asia/Tokyo'), 480)
        self.assertEqual(elapsed('2027-03-27', *night, 'Europe/Lisbon'), 420)
        self.assertEqual(elapsed('2027-10-30', *night, 'Europe/Lisbon'), 540)


class MapTests(unittest.TestCase):
    def test_projection_round_trip(self):
        for point in ([35.01, 135.76], [-33.86, 151.21], [64.15, -21.94]):
            for a, b in zip(point, unproject(*project(point))):
                self.assertAlmostEqual(a, b, places=6)

    def test_window_holds_every_point(self):
        points = [[35.017, 135.6718], [34.967, 135.7727], [35.0036, 135.7786]]
        zoom, left, top = draw_maps.frame(points, (1080, 720), 1.25)
        south, west, north, east = draw_maps.bounds(zoom, left, top, (1080, 720))
        for lat, lon in points:
            self.assertTrue(south < lat < north and west < lon < east)

    def test_example_has_every_map_it_needs(self):
        trip = load_trip(EXAMPLE)
        self.assertEqual(set(needed_maps(trip)) | set(needed_routes(trip)), set(load_media(EXAMPLE)['maps']))

    def test_tile_limit(self):
        with tempfile.TemporaryDirectory() as temp:
            tiles = vector_tiles.Tiles('https://example.invalid/tiles.json', 'test', 0, cache=temp)
            with self.assertRaisesRegex(TripError, 'Stopped after 0 new tiles'):
                tiles.get(3, 1, 1)

    def test_reads_a_tile(self):
        layers = vector_tiles.decode(gzip.compress(sample_tile()))
        self.assertEqual(layers['place'], [(1, {'name': 'Gijón', 'rank': 3}, [[(.5, .25)]])])
        self.assertEqual(layers['water'], [(3, {}, [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)], [(.25, .25), (.25, .75), (.75, .75), (.75, .25), (.25, .25)]])])

    def test_draws_a_tile_with_a_hole(self):
        tiles = SimpleNamespace(get=lambda *_: vector_tiles.decode(sample_tile()))
        image = draw_maps.Map(tiles, 0, 0, 0, (256, 256)).draw()
        near = lambda at, colour: max(abs(a-b) for a, b in zip(image.getpixel(at), ImageColor.getrgb(colour))) < 6
        self.assertTrue(near((20, 128), draw_maps.WATER))
        self.assertTrue(near((128, 160), draw_maps.LAND))

    def test_names_prefer_latin_and_survive_a_plain_font(self):
        tiles = SimpleNamespace(get=lambda *_: {})
        name = draw_maps.Map(tiles, 0, 0, 0, (64, 64)).name
        self.assertEqual(name({'name': '京都', 'name:latin': 'Kyoto'}), 'Kyoto')
        plain = draw_maps.Map(tiles, 0, 0, 0, (64, 64), font=(ImageFont.load_default, False)).name
        self.assertEqual(plain({'name': 'Gijón'}), 'Gijon')
        self.assertEqual(plain({'name': '京都'}), '')

    def test_dashes_and_street_names(self):
        self.assertEqual(draw_maps.dashes([(0, 0), (10, 0)], 4), [[(0, 0), (4, 0)], [(8, 0), (10, 0)]])
        self.assertEqual(draw_maps.straight([(10, 0), (0, 0)], 8), (5, 0, 0))
        self.assertIsNone(draw_maps.straight([(0, 0), (5, 0), (5, 5)], 8))


class RouteTests(Planner):
    def run_shots(self, *args):
        (self.folder/'data.js').write_text('window.TRIP = ' + json.dumps(self.trip) + ';', encoding='utf-8')
        out = io.StringIO()
        with redirect_stdout(out), mock.patch('sys.argv', ['route_shots.py', str(self.folder), *map(str, args)]):
            route_shots.main()
        return out.getvalue()

    def link(self, key, service, weeks=0):
        return route_shots.link(self.trip, needed_routes(self.trip)[key], service, weeks)

    def test_there_and_back_are_two_pictures(self):
        keys = [k for k in needed_routes(self.trip) if 'guesthouse' in k and 'pontocho' in k]
        self.assertEqual(sorted(keys), ['route:guesthouse>pontocho', 'route:pontocho>guesthouse'])

    def test_example_pictures_are_open_data(self):
        for key, item in load_media(EXAMPLE)['maps'].items():
            self.assertIn('OpenStreetMap contributors', item['credit'], key)
            self.assertIn(item.get('service', 'overview'), ('overview', 'Transitous', 'OpenStreetMap'), key)

    def test_links_open_at_the_planned_hour(self):
        google = self.link('route:guesthouse>fushimi', 'google')
        self.assertIn('/Fushimi%20Inari%20Taisha/', google)
        self.assertIn('!5e2!6e0!7e2!8j1807254600!3e3', google)  # 07:10 on 9 Apr 2027, counted as if it were UTC
        self.assertIn('!8j1799997000!', self.link('route:guesthouse>fushimi', 'google', 12))
        self.assertIn('time=2027-04-08T22%3A10%3A00Z', self.link('route:guesthouse>fushimi', 'transitous'))
        self.assertIn('directModes=WALK', self.link('route:kiyomizu>gion', 'transitous'))
        self.assertIn('engine=fossgis_osrm_car', self.link('route:guesthouse>kiyomizu', 'osm'))
        self.assertIsNone(self.link('route:guesthouse>fushimi', 'osm'))

    def test_new_journey_needs_a_picture(self):
        self.assertIn('0 without a picture', self.run_shots('list'))
        self.item(1, 'To Pontocho')['map'] = 'route:to-dinner'
        self.expect_error('1 of 22 journeys have no picture (route:to-dinner)')
        self.assertIn('route:to-dinner\n', self.run_shots('list'))

    def test_add_a_picture(self):
        self.item(1, 'To Pontocho')['map'] = 'route:to-dinner'
        shot = self.folder/'shot.png'
        Image.new('RGB', (2600, 1200), 'white').save(shot)
        self.run_shots('add', 'route:to-dinner', shot, '--crop', '1000,0,1600,1200', '--duration', '1 h 2 min')
        record = load_media(self.folder)['maps']['route:to-dinner']
        self.assertEqual((record['w'], record['h'], record['src']), (1200, 900, 'shots/route-to-dinner.jpg'))
        with Image.open(self.folder/record['src']) as image:
            self.assertEqual(image.size, (1200, 900))
        self.expect_warning('the map says 62 min but the slot is 30 min')
        for crop in ('1000,0,1601,1200', '0,0,10', '0,0,0,10'):
            with self.assertRaisesRegex(TripError, '--crop'):
                self.run_shots('add', 'route:to-dinner', shot, '--crop', crop)
        with self.assertRaisesRegex(TripError, 'not a journey'):
            self.run_shots('add', 'route:nowhere', shot)

    def test_tidy_removes_only_unused_pictures(self):
        before = load_media(self.folder)['maps']
        self.item(1, 'To Pontocho')['map'] = 'route:to-dinner'
        self.expect_warning('route:guesthouse>pontocho: is not used by any journey')
        self.run_shots('tidy')
        self.assertEqual(set(before) - set(load_media(self.folder)['maps']), {'route:guesthouse>pontocho'})
        self.assertFalse((self.folder/before['route:guesthouse>pontocho']['src']).exists())

    def test_drawing_overview_maps_keeps_route_pictures(self):
        media = load_media(self.folder)
        media['maps']['day:2020-01-01'] = media['maps'].pop('stay')
        save_media(self.folder, media)
        drawing = SimpleNamespace(draw=lambda: Image.new('RGB', (1080, 720)))
        with redirect_stdout(io.StringIO()), mock.patch('sys.argv', ['draw_maps.py', str(self.folder)]), \
                mock.patch.object(draw_maps, 'Tiles', lambda *_: SimpleNamespace(fetched=0, bytes=0)), \
                mock.patch.object(draw_maps, 'Map', lambda *_: drawing):
            draw_maps.main()
        self.assertEqual(set(load_media(self.folder)['maps']), set(load_media(EXAMPLE)['maps']))

    def test_own_picture_key(self):
        self.item(1, 'To Pontocho')['map'] = 'to-dinner'
        self.expect_error("must start with 'route:'")

    def test_reads_times(self):
        for text, expected in (('1 h 18 min', 78), ('9–22 min', 22), ('2 h', 120), ('', 0), (None, 0)):
            self.assertEqual(shown_minutes(text), expected)


def sample_tile():
    """A small tile: a town, and a square of water with a square hole."""
    size = lambda value: bytes([value]) if value < 128 else bytes([value & 127 | 128, value >> 7])
    field = lambda number, data: bytes([number << 3 | 2]) + size(len(data)) + data
    number = lambda key, value: bytes([key << 3]) + size(value)
    step = lambda *steps: bytes(2*v if v >= 0 else -2*v-1 for v in steps)
    extent = number(5, 8)
    town = field(2, number(3, 1) + field(2, bytes([0, 0, 1, 1])) + field(4, bytes([9]) + step(4, 2)))
    place = field(3, field(1, b'place') + town + field(3, b'name') + field(3, b'rank') + field(4, field(1, 'Gijón'.encode())) + field(4, number(4, 3)) + extent)
    rings = bytes([9]) + step(0, 0) + bytes([26]) + step(8, 0, 0, 8, -8, 0) + bytes([15])
    rings += bytes([9]) + step(2, -6) + bytes([26]) + step(0, 4, 4, 0, 0, -4) + bytes([15])
    return place + field(3, field(1, b'water') + field(2, number(3, 3) + field(4, rings)) + extent)


class PhotoTests(unittest.TestCase):
    def test_licences(self):
        for name in ('CC0', 'CC BY 4.0', 'CC BY-SA 3.0', 'CC BY-SA 2.0 de', 'Public domain'):
            self.assertTrue(fetch_photos.is_free(name), name)
        for name in ('CC BY-NC 2.0', 'CC BY-ND 4.0', 'CC BY-NC-SA 3.0', 'GFDL', 'Fair use', 'unknown', ''):
            self.assertFalse(fetch_photos.is_free(name), name)

    def test_example_photos_are_credited(self):
        for key, photo in load_media(EXAMPLE)['photos'].items():
            self.assertTrue(fetch_photos.is_free(photo['license']), key)
            self.assertTrue(photo['by'] and photo['page'].startswith('https://commons.wikimedia.org/'), key)

    def test_media_file_round_trip(self):
        with tempfile.TemporaryDirectory() as temp:
            media = {'photos': {'a': {'by': 'Zoë "Z" 掬茶'}}, 'maps': {}}
            save_media(temp, media)
            self.assertEqual(load_media(temp), media)


if __name__ == '__main__':
    unittest.main()
