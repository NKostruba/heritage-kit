"""Перевірка журналу читання без зміни файлів."""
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
LABELS = ('Прочитано повністю', 'Частково', 'Лише OCR', 'Без перегляду')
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
    require(next(rows, None) == HEADER.split(';'), 'Потрібен заголовок ' + HEADER)
    history = {}
    groups = defaultdict(list)
    for row in rows:
        loc = f'Рядок {rows.line_num} · '
        require(len(row) == len(HEADER.split(';')), loc + 'Перевірте кількість полів')
        values = [cell.strip() for cell in row]
        require(all(values[:-2]), loc + 'Порожнє обов’язкове поле')
        key, book, copy, unit, start, end, access, method, fields, reader, day, repeat, reason = values
        require(key not in history, loc + 'Повтор ID ' + key)
        require(unit in UNITS, loc + 'Допустимі одиниці ' + ', '.join(UNITS))
        require(all(re.fullmatch(r'[1-9][0-9]{0,11}', x) for x in (start, end)), loc + 'Межі від 1 до 999999999999 без початкових нулів')
        lo, hi = int(start), int(end)
        require(lo <= hi, loc + 'Початок після кінця')
        try:
            require(date.fromisoformat(day).isoformat() == day, '')
        except ValueError:
            raise ValueError(loc + 'Потрібна дата РРРР-ММ-ДД') from None
        require(method in ACCESS.get(access, ()), loc + 'Несумісні access і method')
        if method == 'full':
            require(fields == 'all', loc + 'Для full вкажіть all')
        if method == 'partial':
            require(fields.casefold() not in ('all', 'none', '-'), loc + 'Опишіть частину, яку оглянули')
        if method == 'none':
            require(fields == 'none', loc + 'Без перегляду вкажіть fields=none')
        group = (book, copy, unit)
        if repeat:
            require(reason, loc + 'Поясніть повтор')
            require(repeat in history, loc + 'Немає попереднього ID ' + repeat)
            old, a, b, old_day = history[repeat]
            require(group == old and lo <= b and a <= hi, loc + 'Повтор має перекривати попередній діапазон тієї самої книги, копії та одиниці')
            require(day >= old_day, loc + 'Повтор датовано раніше')
        else:
            require(not reason, loc + 'Для причини потрібен repeat_of')
            require(not any(lo <= b and a <= hi for a, b, _ in groups[group]),
                    loc + 'Є перекриття. Розділіть діапазон або заповніть repeat_of і reason')
        history[key] = (group, lo, hi, day)
        groups[group].append((lo, hi, 'unavailable' if method == 'none' else method))
    require(history, 'Журнал без записів')
    return groups


def summarize(intervals):
    # Межі відрізків дозволяють обійтися без переліку всіх сторінок.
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
    print('Самоперевірку пройдено')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group(required=True)
    opts.add_argument('path', nargs='?', type=Path, help='Шлях до CSV')
    opts.add_argument('--self-test', action='store_true', help='Вбудовані перевірки в пам’яті')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    try:
        with args.path.open(encoding='utf-8-sig', newline='') as stream:
            display(parse(stream))
    except (ValueError, OSError, csv.Error) as error:
        sys.exit(f'Помилка · {error}')


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    main()
