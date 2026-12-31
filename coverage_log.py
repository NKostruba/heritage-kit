"""Read-only coverage log check."""
import argparse
import csv
from collections import defaultdict
from datetime import date
import io
from pathlib import Path
import re
import sys

HEADER = 'id;book;copy;unit;start;end;access;method;fields;reader;date;repeat_of;reason'
UNITS = ('pdf', 'frame', 'folio_r', 'folio_v')
LEVELS = ('full', 'partial', 'ocr', 'unavailable')
LABELS = ('Read in full', 'Partial', 'OCR only', 'Not inspected')
ACCESS = {
    'open': ('full', 'partial', 'ocr'),
    'blocked': ('none',),
    'missing': ('none',),
    'unchecked': ('none',),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse(stream):
    rows = csv.reader(stream, delimiter=';', strict=True)
    require(next(rows, None) == HEADER.split(';'), 'Expected header ' + HEADER)
    history = {}
    groups = defaultdict(list)
    for row in rows:
        loc = f'Line {rows.line_num} · '
        require(len(row) == len(HEADER.split(';')), loc + 'Wrong field count')
        values = [cell.strip() for cell in row]
        require(all(values[:-2]), loc + 'Empty required field')
        key, book, copy, unit, start, end, access, method, fields, reader, day, repeat, reason = values
        require(key not in history, loc + 'Duplicate ID ' + key)
        require(unit in UNITS, loc + 'Allowed units ' + ', '.join(UNITS))
        require(all(re.fullmatch(r'[1-9][0-9]{0,11}', x) for x in (start, end)), loc + 'Use 1 to 999999999999 without leading zeros')
        lo, hi = int(start), int(end)
        require(lo <= hi, loc + 'Start after end')
        try:
            require(date.fromisoformat(day).isoformat() == day, '')
        except ValueError:
            raise ValueError(loc + 'Expected YYYY-MM-DD') from None
        require(method in ACCESS.get(access, ()), loc + 'Invalid access and method combination')
        if method == 'full':
            require(fields == 'all', loc + 'Use all with full')
        if method == 'partial':
            require(fields.casefold() not in ('all', 'none', '-'), loc + 'Describe the part inspected')
        if method == 'none':
            require(fields == 'none', loc + 'Set fields=none if not inspected')
        group = (book, copy, unit)
        if repeat:
            require(reason, loc + 'Explain the repeat')
            require(repeat in history, loc + 'Unknown prior ID ' + repeat)
            old, a, b, old_day = history[repeat]
            require(group == old and lo <= b and a <= hi, loc + 'Repeat must overlap the prior range for the same book, copy and unit')
            require(day >= old_day, loc + 'Repeat predates original')
        else:
            require(not reason, loc + 'Reason requires repeat_of')
            require(not any(lo <= b and a <= hi for a, b, _ in groups[group]),
                    loc + 'Overlap detected. Split the range or specify repeat_of and reason')
        history[key] = (group, lo, hi, day)
        groups[group].append((lo, hi, 'unavailable' if method == 'none' else method))
    require(history, 'Empty log')
    return groups


def summarize(intervals):
    # Use interval endpoints to avoid enumerating every page.
    changes = defaultdict(list)
    for start, end, level in intervals:
        changes[start].append((level, 1))
        changes[end + 1].append((level, -1))
    active = dict.fromkeys(LEVELS, 0)
    result = {level: [] for level in LEVELS}
    last = None
    for point in sorted(changes):
        level = next((name for name in LEVELS if active[name]), None)
        if level is not None:
            runs = result[level]
            if runs and runs[-1][1] == last - 1:
                runs[-1] = (runs[-1][0], point - 1)
            else:
                runs.append((last, point - 1))
        for name, delta in changes[point]:
            active[name] += delta
        last = point
    return result


def display(groups):
    for group in sorted(groups):
        print(' / '.join(group))
        summary = summarize(groups[group])
        for level, label in zip(LEVELS, LABELS):
            runs = summary[level]
            count = sum(b - a + 1 for a, b in runs)
            ranges = ', '.join(str(a) if a == b else f'{a}–{b}' for a, b in runs)
            print(f'  {label} · {count} · {ranges or "—"}')


def self_test():
    def read(*rows):
        return parse(io.StringIO('\n'.join((HEADER,) + rows)))

    first = 'A;B;C;pdf;2;6;open;partial;names;x;2026-01-02;;'
    second = 'B;B;C;pdf;3;5;open;full;all;x;2026-01-03;A;check'
    groups = read(first, second, second.replace('B;B;', 'D;B;'),
                  first.replace('pdf', 'frame').replace('A;', 'F;'),
                  'G;B;C;pdf;7;9;blocked;none;none;x;2026-01-04;;',
                  'H;B;C;pdf;8;8;open;ocr;names;x;2026-01-05;G;retry')
    require(len(groups) == 2, 'units')
    require(summarize(groups['B', 'C', 'pdf']) == {
        'full': [(3, 5)], 'partial': [(2, 2), (6, 6)],
        'ocr': [(8, 8)], 'unavailable': [(7, 7), (9, 9)]}, 'summary')
    require(summarize([(1, 1, 'full'), (2, 10**10, 'full')])['full'] == [(1, 10**10)], 'range')
    for bad in (first, second.replace('check', ''), second.replace('open', 'blocked'),
                second.replace('full;all', 'full;names'), second.replace('3;5', '5;3'),
                second.replace(';A;', ';Z;'), second.replace('pdf', 'frame'),
                second.replace('3;5', '9;9'), second.replace('3;5', '0;5'),
                second.replace('2026-01-03', '2026-01-01'), second.replace('A;check', ';')):
        try:
            read(first, bad)
        except ValueError:
            continue
        raise RuntimeError('test failed')
    print('Self-test passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group(required=True)
    opts.add_argument('path', nargs='?', type=Path, help='CSV path')
    opts.add_argument('--self-test', action='store_true', help='Run built-in tests in memory')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    try:
        with args.path.open(encoding='utf-8-sig', newline='') as stream:
            display(parse(stream))
    except (ValueError, OSError, csv.Error) as error:
        sys.exit(f'Error · {error}')


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    main()
