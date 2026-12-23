"""Fetch and read vector map tiles (the Mapbox Vector Tile format)."""
import gzip
import hashlib
import json
import struct
import urllib.request
from pathlib import Path

from trip import TripError

CACHE = Path.home()/'.cache'/'trip-day-planner'/'vector'


class Tiles:
    """Tiles named by a TileJSON address, kept on disk and counted against limits."""

    def __init__(self, source, user_agent, max_tiles, max_bytes=50_000_000, cache=CACHE):
        self.source, self.user_agent = source, user_agent
        self.max_tiles, self.max_bytes = max_tiles, max_bytes
        self.fetched = self.bytes = 0
        self.cache = Path(cache)/hashlib.sha256(source.encode()).hexdigest()[:12]
        self.address, self.read = None, {}

    def _download(self, url):
        request = urllib.request.Request(url, headers={'User-Agent': self.user_agent})
        with urllib.request.urlopen(request, timeout=30) as reply:
            return reply.read()

    def get(self, zoom, x, y):
        key = (zoom, x, y)
        if key not in self.read:
            path = self.cache/f'{zoom}-{x}-{y}.pbf'
            if not path.exists():
                if self.fetched >= self.max_tiles or self.bytes >= self.max_bytes:
                    raise TripError(f'Stopped after {self.fetched} new tiles, the limit for one run. '
                                    'Finished maps are saved. Run it again to draw the rest.')
                if not self.address:
                    self.address = json.loads(self._download(self.source))['tiles'][0]
                data = self._download(self.address.format(z=zoom, x=x, y=y))
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                self.fetched += 1
                self.bytes += len(data)
            self.read[key] = decode(path.read_bytes())
        return self.read[key]


def _varint(data, at):
    value = shift = 0
    while True:
        byte = data[at]
        at += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value, at
        shift += 7


def _fields(data):
    """(field number, value) pairs of a protobuf message."""
    at = 0
    while at < len(data):
        tag, at = _varint(data, at)
        kind = tag & 7
        if kind == 0:
            value, at = _varint(data, at)
        else:
            size, at = _varint(data, at) if kind == 2 else ({1: 8, 5: 4}[kind], at)
            value, at = data[at:at+size], at+size
        yield tag >> 3, value


def _numbers(data):
    at, out = 0, []
    while at < len(data):
        value, at = _varint(data, at)
        out.append(value)
    return out


def _signed(value):
    return (value >> 1) ^ -(value & 1)


def _value(data):
    for field, value in _fields(data):
        if field == 1:
            return value.decode('utf-8')
        if field in (2, 3):
            return struct.unpack('<f' if field == 2 else '<d', value)[0]
        return _signed(value) if field == 6 else bool(value) if field == 7 else value


def _geometry(commands):
    """Lists of (x, y) points: one per point set, line or ring."""
    parts, x, y, at = [], 0, 0, 0
    while at < len(commands):
        command, count = commands[at] & 7, commands[at] >> 3
        at += 1
        if command == 7:
            parts[-1].append(parts[-1][0])
            continue
        for _ in range(count):
            x, y = x + _signed(commands[at]), y + _signed(commands[at+1])
            at += 2
            if command == 1:
                parts.append([])
            parts[-1].append((x, y))
    return parts


def decode(data):
    """{layer: [(shape, tags, parts)]}. Shape is 1 point, 2 line, 3 polygon; parts run from 0 to 1."""
    if data[:2] == b'\x1f\x8b':
        data = gzip.decompress(data)
    layers = {}
    for field, layer in _fields(data):
        if field != 3:
            continue
        name, keys, values, features, extent = '', [], [], [], 4096
        for number, value in _fields(layer):
            if number == 1:
                name = value.decode('utf-8')
            elif number == 2:
                features.append(value)
            elif number == 3:
                keys.append(value.decode('utf-8'))
            elif number == 4:
                values.append(_value(value))
            elif number == 5:
                extent = value
        layers[name] = []
        for feature in features:
            parts = dict(_fields(feature))
            tags = _numbers(parts.get(2, b''))
            layers[name].append((parts.get(3, 0),
                                 {keys[k]: values[v] for k, v in zip(tags[::2], tags[1::2])},
                                 [[(px/extent, py/extent) for px, py in part] for part in _geometry(_numbers(parts.get(4, b'')))]))
    return layers
