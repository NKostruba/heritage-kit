"""Перевірка та показ погоджених фрагментів PNG у кольорі або відтінках сірого."""
import argparse
import base64
import csv
import hashlib
from pathlib import Path
import struct
import tempfile
import zlib

HEADER = 'claim;mention;image;x;y;width;height;sha256;permission'.split(';')
MAGIC = b'\x89PNG\r\n\x1a\n'
LIMIT = 48 * 1024**2
REJECTED = 'відхилено'


def require(ok, message='Помилка фрагмента, шляху чи PNG. Потрібен непрозорий PNG без черезрядкової розгортки, RGB або сірий, 8 біт на канал.'):
    if not ok:
        raise ValueError(message)


def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))


def encode(w, h, mode, scanlines):
    head = struct.pack('>IIBBBBB', w, h, 8, mode, 0, 0, 0)
    return MAGIC + chunk(b'IHDR', head) + chunk(b'IDAT', zlib.compress(scanlines)) + chunk(b'IEND', b'')


def decode(data):
    require(data.startswith(MAGIC))
    pos = 8
    compressed = bytearray()
    while True:
        require(pos + 12 <= len(data))
        size, tag = struct.unpack_from('>I4s', data, pos)
        end = pos + 8 + size
        require(end + 4 <= len(data))
        require(zlib.crc32(data[pos+4:end]) == struct.unpack_from('>I', data, end)[0])
        body = data[pos+8:end]
        if pos == 8:
            require(tag == b'IHDR' and size == 13)
            width, height, depth, mode, compression, filtering, interlace = struct.unpack('>IIBBBBB', body)
            require(0 < width <= 20000 and 0 < height <= 20000 and width * height <= 20_000_000)
            require(depth == 8 and mode in (0, 2) and (compression, filtering, interlace) == (0, 0, 0))
        elif tag == b'IDAT':
            compressed.extend(body)
        elif tag == b'IEND':
            require(not size and end + 4 == len(data))
            break
        else:
            require(tag[0] & 32 and tag not in (b'tRNS', b'acTL', b'fcTL', b'fdAT'))
        pos = end + 4
    channels = 1 if mode == 0 else 3
    stride = 1 + width * channels
    decoder = zlib.decompressobj()
    try:
        raw = decoder.decompress(compressed, height * stride + 1)
    except zlib.error as exc:
        raise ValueError('Помилка фрагмента, шляху чи PNG. Потрібен непрозорий PNG без черезрядкової розгортки, RGB або сірий, 8 біт на канал.') from exc
    require(len(raw) == height * stride and decoder.eof and not decoder.unused_data)
    return width, height, channels, raw


def crop(data, x, y, w, h):
    width, height, n, raw = decode(data)
    require(min(x, y) >= 0 and 0 < w <= 2400 and 0 < h <= 1200
            and x + w <= width and y + h <= height
            and w * h <= min(1_000_000, width * height // 2), 'Фрагмент поза межами. Виберіть менший прямокутник до половини сторінки.')
    stride = width * n + 1
    end = (x + w) * n
    above = bytearray(end)
    result = bytearray()
    for r in range(y + h):
        start = stride * r
        method = raw[start]
        require(method <= 4)
        line = bytearray(raw[start+1:start+1+end])
        if method:
            for i, value in enumerate(line):
                a = line[i-n] if i >= n else 0
                b = above[i]
                if method == 1:
                    predictor = a
                elif method == 2:
                    predictor = b
                elif method == 3:
                    predictor = (a+b)//2
                else:
                    c = above[i-n] if i >= n else 0
                    p = a+b-c
                    da, db, dc = abs(p-a), abs(p-b), abs(p-c)
                    predictor = a if da <= db and da <= dc else b if db <= dc else c
                line[i] = (value + predictor) & 255
        if r >= y:
            result.append(0)
            result.extend(line[x*n:])
        above = line
    return encode(w, h, 0 if n == 1 else 2, result)


def rows(root):
    table = root/'06_Research/excerpts.csv'
    if not table.exists():
        return
    require(table.resolve().is_relative_to(root.resolve()) and table.is_file())
    with table.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';', strict=True)
        require(reader.fieldnames == HEADER, 'Звірте заголовок excerpts.csv.')
        seen = set()
        for row in reader:
            require(None not in row and None not in row.values())
            require(row['permission'] in ('yes', 'no', '') and row['claim'] and row['claim'] not in seen,
                    'Звірте ключі тез, повторні рядки і поле permission у excerpts.csv.')
            seen.add(row['claim'])
            yield row


def render(root, d, row):
    key = row['claim']
    mention = row['mention']
    require(any(e['claim'] == key and e['mention'] == mention for e in d['evidence'])
            and any(m['id'] == mention for m in d['mentions']), 'Теза та згадка мають бути пов’язані через evidence.csv.')
    name = row['image']
    p = Path(name)
    require(not p.anchor and '..' not in p.parts and ':' not in name and '\\' not in name
            and p.suffix.lower() == '.png' and p.parts[0] in ('04_Photos', '05_Documents'))
    source = (root/p).resolve()
    require(source.is_relative_to(root.resolve()) and source.is_file())
    with source.open('rb') as f:
        data = f.read(LIMIT+1)
    require(len(data) <= LIMIT)
    return crop(data, *(int(row[k]) for k in ('x', 'y', 'width', 'height')))


def approved(root, d):
    root = Path(root)
    visible = {p['id'] for p in d['people'] if p['show'] == 'yes'}
    allowed = {c['id'] for c in d['claims'] if c['show'] == 'yes' and c['person'] in visible
               and c['status'] != REJECTED and (not c['parent'] or c['parent'] in visible)}
    output = {}
    total = 0
    for row in rows(root):
        key = row['claim']
        if row['permission'] != 'yes' or key not in allowed:
            continue
        data = render(root, d, row)
        require(hashlib.sha256(data).hexdigest() == row['sha256'], 'Контрольна сума фрагмента відсутня або змінилася. Перевірте фрагмент повторно до погодження.')
        total += len(data)
        require(total <= 24 * 1024**2, 'Сумарний розмір фрагментів перевищує 24 МіБ.')
        output[key] = 'data:image/png;base64,' + base64.b64encode(data).decode('ascii')
    return output


def preview(root, d, key):
    entries = [r for r in rows(root) if r['claim'] == key]
    require(len(entries) == 1, 'Не знайдено єдиного рядка для цієї тези.')
    data = render(root, d, entries[0])
    folder = root/'06_Research'
    require(folder.resolve().is_relative_to(root.resolve()))
    with tempfile.NamedTemporaryFile(dir=folder, prefix='private-', suffix='.png', delete=False) as f:
        f.write(data)
    print(f.name)
    print('SHA-256', hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    import kit
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=kit.ROOT)
    parser.add_argument('action', choices=['preview'])
    parser.add_argument('claim')
    args = parser.parse_args()
    try:
        preview(args.root, kit.audit(args.root), args.claim)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
