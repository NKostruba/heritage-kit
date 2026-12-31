"""Local read-only checks."""
import argparse
import contextlib
import csv
import io
import re
from collections import defaultdict, deque
from pathlib import Path
import kit


def trace(data, mid):
    mentions = {m['id']: m for m in data['mentions']}
    if mid not in mentions:
        raise ValueError('Unknown mention ' + mid)
    m = mentions[mid]
    direct = {e['claim'] for e in data['evidence'] if e['mention'] == mid}
    related = {x['id'] for x in mentions.values() if x['id'] != mid and
               (x['event'] == m['event'] or (m['origin'] and x['origin'] == m['origin']))}
    possible = {e['claim'] for e in data['evidence'] if e['mention'] in related} - direct
    people = {m['person']}
    for c in data['claims']:
        if c['id'] in direct:
            people.update(filter(None, (c['person'], c['parent'])))
    return {
        'Direct claims': direct,
        'Direct claims marked for display': {c['id'] for c in data['claims']
            if c['id'] in direct and c['show'] == 'yes'},
        'Other mentions sharing event or origin': related,
        'Claims to cross-check': possible,
        'People': people,
        'Review items for this mention': {r['id'] for r in data['review'] if r['mention'] == mid},
        'Requests involving these people that need review':
            {r['id'] for r in data['requests'] if r['person'] in people},
    }


def sample(data, limit):
    if limit < 1:
        raise ValueError('Use a positive sample size.')
    origins = {m['id']: m['origin'] for m in data['mentions']}
    groups = defaultdict(list)
    for row in data['evidence']:
        groups[origins[row['mention']]].append((row['claim'], row['mention']))
    queues = deque((key, deque(sorted(rows))) for key, rows in sorted(groups.items()))
    used = set()
    while queues and len(used) < limit:
        key, rows = queues.popleft()
        while rows:
            claim, mention = rows.popleft()
            if claim not in used:
                used.add(claim)
                yield (claim, mention, key or '?')
                break
        if rows:
            queues.append((key, rows))


def quotes(root, data):
    groups = defaultdict(list)
    for m in data['mentions']:
        groups[m['source']].append(m)
    for source, rows in groups.items():
        path = (root / source).resolve()
        lines = None
        if path.is_relative_to(root.resolve()) and path.suffix.lower() == '.txt' and path.is_file():
            try:
                if path.stat().st_size <= 8 * 1024**2:
                    lines = path.read_text(encoding='utf-8-sig').splitlines()
            except (UnicodeError, OSError):
                pass
        for row in rows:
            match = re.fullmatch(r'(?:line|рядок) ([1-9][0-9]{0,8})', row['locator'], re.I)
            if lines is None or not match:
                yield row['id'], 'SKIP'
                continue
            index = int(match[1]) - 1
            if index >= len(lines):
                yield row['id'], 'RANGE'
            elif row['quote'] and row['quote'] in lines[index]:
                yield row['id'], 'MATCH'
            else:
                yield row['id'], 'CHECK'


def album_current(root):
    import provenance
    return provenance.album_current(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=kit.ROOT)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('trace').add_argument('mention')
    actions.add_parser('sample').add_argument('size', type=int)
    actions.add_parser('quotes')
    actions.add_parser('album')
    args = parser.parse_args()
    root = args.root.resolve()
    if not (root/'.heritage').is_file():
        parser.error('Specify a workspace with --root.')
    try:
        if args.action == 'album':
            with contextlib.redirect_stdout(io.StringIO()):
                current = album_current(root)
            if not current:
                raise ValueError('Album or dependencies changed, missing or unverified. Pause display.')
            print('Album matches current output. Check permissions separately.')
            return 0
        with contextlib.redirect_stdout(io.StringIO()):
            data = kit.audit(root)
        if args.action == 'trace':
            for key, values in trace(data, args.mention).items():
                print(key, '·', ', '.join(sorted(values)) or '—')
        elif args.action == 'sample':
            for item in sample(data, args.size):
                print(*item, sep=' · ')
        else:
            results = list(quotes(root, data))
            for item in results:
                print(*item)
            return int(not results or any(code != 'MATCH' for _, code in results))
        return 0
    except (ValueError, OSError, csv.Error, RuntimeError) as exc:
        parser.error(('Display not verified. ' if args.action == 'album' else '') + str(exc))


if __name__ == '__main__':
    import sys
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    raise SystemExit(main())
