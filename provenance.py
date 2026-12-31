"""Source integrity and private dependency snapshots."""
import argparse
from collections import defaultdict
import contextlib
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile

import kit

PRIVATE = '06_Research/provenance'
ALBUM = '11_Publications/album.html'
ERRORS = (OSError, ValueError, RuntimeError, csv.Error)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()


def local(root, name):
    key = Path(name)
    if not key.parts or key.anchor or '..' in key.parts or ':' in str(key) or '\\' in str(name):
        raise ValueError('Unsafe workspace path')
    path = root/key
    if path.resolve() != root.resolve()/key:
        raise ValueError('Unsafe workspace path')
    return path


def private(root, name):
    return local(root, PRIVATE+'/'+name+'.json')


def read_json(path):
    obj = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(obj, dict):
        raise ValueError('Invalid provenance or excerpt data')
    return obj


def write_json(path, obj, previous):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        temp = Path(out.name)
        out.write((json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)+'\n').encode())
    try:
        if (read_json(path) if path.exists() else None) != previous:
            raise ValueError('Concurrent edit. Check the latest version.')
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def baseline(root):
    path = private(root, 'sources')
    if not path.exists():
        return None
    data = read_json(path)
    if data.get('version') != 1 or not isinstance(data.get('history'), list):
        raise ValueError('Invalid provenance or excerpt data')
    for item in data['history']:
        if (not isinstance(item, dict) or not isinstance(item.get('source'), str)
                or not re.fullmatch('[a-f0-9]{64}', str(item.get('sha256')))):
            raise ValueError('Invalid provenance or excerpt data')
    return data


def latest(data):
    return {entry['source']: entry['sha256'] for entry in data['history']} if data else {}


def sources(rows):
    paths = defaultdict(list)
    for row in rows:
        paths[Path(row['source']).as_posix()].append(row['id'])
    return paths


def trust(root, source, expected, previous=None):
    """Register a previously verified SHA-256."""
    kit.check_language(root)
    path = local(root, source)
    source = path.relative_to(root).as_posix()
    if source not in sources(kit.read(root, 'mentions')):
        raise ValueError('Use a source path from mentions.csv.')
    expected = expected.lower()
    if not re.fullmatch('[a-f0-9]{64}', expected) or sha(path) != expected:
        raise ValueError('Expected SHA-256 does not match the file.')
    old = baseline(root)
    last = latest(old).get(source)
    if last == expected:
        return
    if last != (previous.lower() if previous else None):
        raise ValueError('Check the previous trusted digest and supply --previous.')
    record = dict(source=source, sha256=expected, utc=datetime.now(timezone.utc).isoformat())
    history = old['history'] if old else []
    write_json(private(root, 'sources'), dict(version=1, history=history+[record]), old)


def inspect_sources(root, rows, include_retired=False):
    expected = latest(baseline(root))
    paths = sources(rows)
    names = set(paths)
    if include_retired:
        names.update(expected)
    for name in sorted(names):
        actual = None
        try:
            actual = sha(local(root, name))
            state = ('UNTRACKED' if name not in expected else
                     'OK' if actual == expected[name] else 'CHANGED')
        except FileNotFoundError:
            state = 'MISSING'
        except (ValueError, OSError, RuntimeError):
            state = 'UNREADABLE'
        yield dict(source=name, status=state, sha256=actual, expected=expected.get(name),
                   mentions=sorted(paths[name]))


def source_status(root):
    kit.check_language(root)
    return list(inspect_sources(root, kit.read(root, 'mentions'), True))


def require_intact(records):
    errors = [item['status']+' '+item['source']+' '+','.join(item['mentions'])
              for item in records if item['status'] not in ('OK', 'UNTRACKED')]
    if errors:
        raise ValueError(' | '.join(errors))


def assert_trusted_if_known(root):
    require_intact(source_status(root))


def excerpt_hash(root, cids):
    import excerpts
    selected = []
    for row in excerpts.rows(root):
        if row['claim'] in cids and row['permission'] == 'yes':
            image = local(root, row['image'])
            if Path(row['image']).parts[0] not in ('04_Photos', '05_Documents'):
                raise ValueError('Unsafe workspace path')
            selected.append(digest([row, sha(image)]))
    return sorted(selected)


def snapshot(root, target, claims=None, theme='archive'):
    path = local(root, target)
    with contextlib.redirect_stdout(io.StringIO()):
        data = kit.audit(root)
    if claims is None:
        if path.read_bytes() != kit.album_html(root, theme).encode('utf-8'):
            raise ValueError('Album changed. Review before display.')
        cids = {r['id'] for r in data['claims'] if r['show'] == 'yes'}
        people = [r for r in data['people'] if r['show'] == 'yes']
    else:
        cids = set(claims)
        if not cids or cids - {r['id'] for r in data['claims']}:
            raise ValueError('Supply existing claim IDs.')
        people = []
    selected = {name:[r for r in data.get(name, []) if r['claim'] in cids]
                for name in ('evidence', 'relationships', 'decisions')}
    selected['claims'] = [r for r in data['claims'] if r['id'] in cids]
    mids = {r['mention'] for r in selected['evidence']}
    selected['mentions'] = [m for m in data['mentions'] if m['id'] in mids]
    selected['review'] = [r for r in data['review'] if r['mention'] in mids]
    if claims is not None:
        pids = {m['person'] for m in selected['mentions']}
        for c in selected['claims']:
            pids.update((c['person'], c['parent']))
        people = [r for r in data['people'] if r['id'] in pids]
    selected['people'] = people
    records = list(inspect_sources(root, selected['mentions']))
    require_intact(records)
    result = dict(version=1, target=target, sha256=sha(path), claims=sorted(cids),
                rows={k:sorted(map(digest, v)) for k,v in selected.items()},
                excerpts=excerpt_hash(root, cids),
                sources={r['source']:r['sha256'] for r in records})
    if claims is None:
        result['theme'] = theme
    return result


def record(root, name, target, claims=None, theme='archive'):
    path = private(root, name)
    old = read_json(path) if path.exists() else None
    snap = snapshot(root, target, claims, theme)
    write_json(path, snap, old)


def record_album(root, theme='archive'):
    record(root, 'album', ALBUM, theme=theme)


def album_current(root):
    try:
        saved = read_json(private(root, 'album'))
        return saved == snapshot(root, ALBUM, theme=saved.get('theme'))
    except ERRORS:
        return False


def bio_key(root, path):
    key = local(root, path).relative_to(root).as_posix()
    if not key.startswith(('02_People/', 'wiki/', '06_Research/')) or key.startswith(PRIVATE+'/'):
        raise ValueError('Use a biography in 02_People, wiki or 06_Research.')
    return 'bio-'+digest(key), key


def record_bio(root, path, claims):
    name, target = bio_key(root, path)
    record(root, name, target, claims)


def bio_current(root, path):
    try:
        name, target = bio_key(root, path)
        old = read_json(private(root, name))
        return isinstance(old.get('claims'), list) and all(isinstance(s, str) for s in old['claims']) and (
            old == snapshot(root, target, old['claims']))
    except ERRORS:
        return False


def publications(root):
    folder = local(root, PRIVATE)
    if private(root, 'album').exists() or local(root, ALBUM).exists():
        yield ALBUM, album_current(root)
    for entry in sorted(folder.glob('bio-*.json')):
        target = entry.name
        try:
            manifest = read_json(local(root, entry.relative_to(root).as_posix()))
            if isinstance(manifest.get('target'), str):
                target = manifest['target']
            key, _ = bio_key(root, target)
            current = entry == private(root, key) and bio_current(root, target)
        except ERRORS:
            current = False
        yield target, current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=kit.ROOT)
    actions = parser.add_subparsers(dest='action', required=True)
    actions.add_parser('sources', help='Check mention sources against trusted checksums.')
    actions.add_parser('publications', help='Check the album and all tracked biographies.')
    pin = actions.add_parser('trust', help='Register a previously verified SHA-256.')
    pin.add_argument('source')
    pin.add_argument('sha256')
    pin.add_argument('--previous')
    bio = actions.add_parser('record-bio', help='Record a reviewed biography and its claims.')
    bio.add_argument('path')
    bio.add_argument('claims', nargs='+')
    actions.add_parser('bio', help='Check a saved biography snapshot.').add_argument('path')
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if not (root/'.heritage').is_file():
            raise ValueError('Use --root to specify a workspace.')
        kit.check_language(root)
        if args.action == 'publications':
            results = list(publications(root))
            for path, current in results:
                print('CURRENT' if current else 'REVIEW', path, sep=' · ')
            if not results:
                print('—')
            return int(not results or not all(current for _, current in results))
        if args.action == 'sources':
            rows = source_status(root)
            for row in rows:
                print(row['status'], row['source'], ','.join(row['mentions']) or '—',
                      row['sha256'] or '—', row['expected'] or '—', sep=' · ')
            if not rows:
                print('No sources to verify.')
            return int(not rows or any(r['status'] != 'OK' for r in rows))
        if args.action == 'trust':
            trust(root, args.source, args.sha256, args.previous)
        elif args.action == 'record-bio':
            record_bio(root, args.path, args.claims)
        elif not bio_current(root, args.path):
            print('STALE')
            return 1
        print('OK')
        return 0
    except ERRORS as error:
        parser.error(str(error))


if __name__ == '__main__':
    for stream in (sys.stderr, sys.stdout):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    raise SystemExit(main())
