"""Private, read-only reports on parent links and recurring mentions."""
import argparse
import csv
import sys
from collections import defaultdict, deque
from pathlib import Path

sys.dont_write_bytecode = True
import kit

OK, MAYBE, CONFLICT, NO = 'confirmed', 'hypothesis', 'disputed', 'rejected'


def reach(graph, start, skip=None):
    seen = {start}
    pending = deque([start])
    while pending:
        src = pending.popleft()
        for dst in graph[src]:
            if dst not in seen and (src, dst) != skip:
                pending.append(dst)
                seen.add(dst)
    return seen


def impact(people, claims, start):
    links = defaultdict(set)
    confirmed = defaultdict(set)
    open_pairs = defaultdict(list)
    for row in claims:
        child, parent, status = row['person'], row['parent'], row['status']
        if not parent or status == NO:
            continue
        if status not in (OK, MAYBE, CONFLICT, kit.WORKING) or child not in people or parent not in people:
            raise ValueError('Check row ' + row['id'])
        links[child].add(parent)
        if status == OK:
            confirmed[child].add(parent)
        else:
            open_pairs[child, parent].append((row['id'], status))

    certain = reach(confirmed, start)
    all_ids = reach(links, start)
    # Start from all confirmed routes, then expand the frontier one step at a time.
    assigned = {}
    groups = defaultdict(set)
    pending = deque(sorted(certain))
    while pending:
        child = pending.popleft()
        for parent in sorted(links[child]):
            if parent in certain or parent in assigned:
                continue
            first = assigned.get(child, (child, parent))
            assigned[parent] = first
            groups[first].add(parent)
            pending.append(parent)
    rows = []
    for pair, items in open_pairs.items():
        if pair[0] in all_ids:
            lost = all_ids - reach(links, start, pair)
            rows.append((pair, groups[pair], lost, sorted(items)))
    rows.sort(key=lambda r: (-len(r[1]), -len(r[2]), r[0]))
    return certain - {start}, all_ids - {start}, rows


def events(people, mentions, start):
    selected = defaultdict(list)
    others = defaultdict(set)
    for row in mentions:
        pid, event = row['person'], row['event']
        if not event or pid not in people:
            raise ValueError('Check row ' + row['id'])
        if pid == start:
            selected[event].append(row)
        else:
            others[event].add(pid)
    return [(e, selected[e], sorted(others[e])) for e in sorted(selected)]


def ids(group):
    return ', '.join(sorted(group)) or '—'


def route(data,kind):
    kinds={r['claim']:r['kind'] for r in data['relationships']}
    for row in data['claims']:
        actual=kinds.get(row['id'],'unknown')
        if kind=='all' or kind==actual:
            yield row


def report(root, action, person, kind='all'):
    kit.check_language(root)
    people = [r['id'] for r in kit.read(root, 'people')]
    if len(set(people)) != len(people) or '' in people:
        raise ValueError('Missing or duplicate person ID')
    people = set(people)
    if person not in people:
        raise ValueError('Unknown person ID ' + person)
    if action == 'impact':
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            data=kit.audit(root)
        certain, total, rows = impact(people, route(data,kind), person)
        print('Relationship filter ·',kind)
        print('Confirmed route available ·', len(certain), ids(certain))
        print('All reachable IDs excluding the root ·', len(total), ids(total))
        print('Counts use recorded statuses. Check parentage type and evidence strength separately.')
        for (src, dst), group, lost, items in rows:
            print(src, '→', dst, '·', ', '.join(f'{k} ({s})' for k, s in items))
            print('  First open link for ·', len(group), ids(group))
            print('  Unreachable without this pair ·', len(lost), ids(lost))
        if not rows:
            print('No open parent links in this branch.')
    else:
        rows = events(people, kit.read(root, 'mentions'), person)
        print('Distinct events ·', len(rows))
        for event, mentions, other in rows:
            print(event, '· other IDs in this event ·', ids(other))
            for m in mentions:
                print(' ', m['id'], m['role'], '·', m['source'], m['locator'],
                      '· origin', m['origin'] or '?')


def self_test():
    people = set('RABCDXY')
    edges = [('R','A',OK), ('R','B',OK), ('A','C',CONFLICT), ('B','C',OK),
             ('C','D',OK), ('A','X',MAYBE), ('X','Y',CONFLICT), ('B','Y',NO)]
    def run(data):
        claims = [dict(id=str(i), person=a, parent=b, status=s)
                  for i, (a,b,s) in enumerate(data)]
        good, total, rows = impact(people, claims, 'R')
        return good, total, {p:(g,l) for p,g,l,_ in rows}
    good, total, by_pair = run(edges)
    if good != set('ABCD') or total != set('ABCDXY') or by_pair['A','C'] != (set(),set()):
        raise AssertionError('diamond')
    if by_pair['A','X'] != (set('XY'),set('XY')) or by_pair['X','Y'] != (set(),{'Y'}):
        raise AssertionError('nested')
    _, _, changed = run(edges + [('B','X',MAYBE), ('Y','R',MAYBE)])
    if changed['A','X'] != (set('XY'),set()):
        raise AssertionError('alternative')
    data = [dict(person=p,event=e,role=r) for p,e,r in
            [('A','1','godparent'),('A','1','index'),('A','2','witness'),
             ('B','1','child'),('B','3','witness')]]
    rows = events(people, data, 'A')
    if len(rows) != 2 or len(rows[0][1]) != 2 or rows[0][2] != ['B']:
        raise AssertionError('events')
    print('Four checks passed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--kind',choices=('all',*kit.KINDS),default='all')
    parser.add_argument('action', nargs='?', choices=['impact', 'events'])
    parser.add_argument('person', nargs='?')
    args = parser.parse_args()
    if args.self_test and not args.action:
        return self_test()
    if args.self_test or not args.person:
        parser.error('impact ID | events ID | --self-test')
    try:
        report(args.root, args.action, args.person, args.kind)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    main()
