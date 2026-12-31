"""Попередня перевірка, копіювання та звірка проєкту Heritage Kit 1.5."""
import argparse
import contextlib
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import unicodedata

sys.dont_write_bytecode = True
import kit

ARCHIVE = '09_Backups/upgrade-v1'
MANIFEST = ARCHIVE + '/manifest.json'
LEGACY = set("""checks.py links.py coverage_log.py CHECKS.md LINKS.md COVERAGE.md
FIRST-CASE.md SEARCH.md ROLES.md READING.md CONTINUE.md PRACTICE.md FIELDWORK.md
STORIES.md OPERATIONS.md practice.py LICENSE kit.py fetch.py view.html README.md
METHOD.md AGENTS.md CLAUDE.md WORKFLOW.md test_kit.py team.py TEAM.md demo.html START.html
.agents/skills/heritage-start/SKILL.md .agents/skills/heritage-start/agents/openai.yaml
.claude/skills/heritage-start/SKILL.md""".split())
for role in ('coordinator', 'downloader', 'family', 'reviewer', 'presenter'):
    LEGACY.update((f'.codex/agents/{role}.toml', f'.claude/agents/{role}.md'))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe(path):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode) and not getattr(info, 'st_file_attributes', 0) & 1024,
            f'Посилання або точка повторного аналізу: {path}')
    require(stat.S_ISDIR(info.st_mode) or (stat.S_ISREG(info.st_mode) and info.st_nlink == 1),
            f'Спеціальний файл або жорстке посилання: {path}')
    return info


def root_path(path):
    require('..' not in path.parts, 'Використовуйте прямі шляхи без ..')
    path = path.absolute()
    for part in reversed(path.parents):
        safe(part)
    safe(path)
    require(path.is_dir() and path.name, 'Очікується папка проєкту')
    return path


def digest(path):
    info = safe(path)
    with path.open('rb') as f:
        require(os.path.samestat(info, os.fstat(f.fileno())), f'Файл змінено: {path}')
        return hashlib.file_digest(f, 'sha256').hexdigest()


def key(name):
    return unicodedata.normalize('NFC', name).casefold()


def check_name(name):
    require(name and name.rstrip(' .') == name and not re.fullmatch(
                r'CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]',
                name.split('.')[0].rstrip(), re.I)
            and not any(ord(c) < 32 or c in '<>:"/\\|?*' for c in name),
            f'Небезпечна назва: {name!r}')


def inventory(root):
    root_path(root)
    result = {}
    seen = set()

    def visit(folder):
        for p in sorted(folder.iterdir()):
            check_name(p.name)
            rel = p.relative_to(root).as_posix()
            ident = key(rel)
            require(ident not in seen, f'Збіг назв: {rel}')
            seen.add(ident)
            require(key(p.name) not in {'.busy', '.git', 'fetch.lock'} and
                    not ident.endswith(('.part', '.partial', '.lock')), f'Зайнято або небезпечно: {rel}')
            if stat.S_ISDIR(safe(p).st_mode):
                result[rel] = None
                visit(p)
            else:
                result[rel] = digest(p)
    visit(root)
    for name in result:
        if name.startswith('03_Families/') and name.split('/')[2:3] == ['handoffs'] and name.count('/') == 3:
            require(result.get(name + '/packet.json') and result.get(name + '/READY')
                    and result[name + '/packet.json'] == (root/name/'READY').read_text(encoding='ascii').strip(),
                    f'Неповний або пошкоджений пакет: {name}')
    return result


def audit(root):
    require((root/'.heritage').read_text(encoding='utf8') in ('private', 'demo'), 'Некоректна позначка проєкту')
    kit.check_language(root)
    with contextlib.redirect_stdout(io.StringIO()):
        kit.audit(root)


def verify(root):
    root = root_path(Path(root))
    current = inventory(root)
    require((root/'.heritage-schema').read_bytes() == b'2', 'Очікується схема 2')
    checksum = current.pop(MANIFEST)
    history = json.loads((root/MANIFEST).read_text(encoding='utf8'))
    require(history['language'] == kit.LANGUAGE and history['schema'] == 2 and
            current == history['after'], 'Вміст не відповідає початковому зрізу')
    for name, old in history['before'].items():
        target = ARCHIVE + '/' + name + '.bak' if name in LEGACY or name == '.heritage-language' else name
        require(current[target] == old, f'Розбіжність з оригіналом: {name}')
    audit(root)
    print('SHA-256', checksum)
    return checksum


def publish(stage, dest):
    # Fail rather than replacing an empty directory created by a concurrent writer.
    if os.name == 'nt':
        stage.rename(dest)
        return
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    a, b = os.fsencode(stage), os.fsencode(dest)
    if sys.platform.startswith('linux') and hasattr(libc, 'renameat2'):
        rc = libc.renameat2(-100, a, -100, b, 1)  # RENAME_NOREPLACE
    elif sys.platform == 'darwin' and hasattr(libc, 'renamex_np'):
        rc = libc.renamex_np(a, b, 4)  # RENAME_EXCL
    else:
        raise OSError('Перейменування без заміни недоступне')
    if rc:
        raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))


def migrate(source, destination, apply=False):
    src = root_path(Path(source))
    dest = Path(destination).absolute()
    check_name(dest.name)
    require(dest.parent == src.parent and not any(key(p.name) == key(dest.name) for p in src.parent.iterdir()),
            'Виберіть нову папку поруч з оригіналом')
    require(not kit.ROOT.is_relative_to(src), 'Запускайте з окремого довіреного комплекту')
    before = inventory(src)
    require('.heritage' in before and '.heritage-schema' not in before and LEGACY.issubset(before), 'Потрібен повний проєкт 1.5')
    require(all(before[x] for x in LEGACY), 'Бракує файлів попереднього комплекту')
    audit(src)
    archived = LEGACY | {'.heritage-language'}
    keep = {n: h for n, h in before.items() if n not in archived}
    incoming = {}
    for name in kit.FILES:
        path = Path(name)
        require(not path.anchor and '..' not in path.parts and path.as_posix() == name,
                f'Небезпечний шлях комплекту: {name}')
        for component in path.parts:
            check_name(component)
        for part in path.parents:
            safe(kit.ROOT/part)
        incoming[name] = digest(kit.ROOT/name)
    markers = {'.heritage-language': kit.LANGUAGE.encode('ascii'), '.heritage-schema': b'2'}
    expected = dict(keep)
    names = {key(n): n for n in keep}
    require(key(ARCHIVE) not in names, 'Папка архіву вже існує')

    def add(name, value):
        for parent in reversed(Path(name).parents):
            if parent == Path('.'):
                continue
            folder = parent.as_posix()
            require(names.setdefault(key(folder), folder) == folder and
                    expected.setdefault(folder, None) is None, f'Конфлікт папки: {folder}')
        require(key(name) not in names, f'Конфлікт файла: {name}')
        names[key(name)] = name
        expected[name] = value

    for n, h in incoming.items():
        add(n, h)
    for n, raw in markers.items():
        add(n, hashlib.sha256(raw).hexdigest())
    for n in sorted(archived.intersection(before)):
        add(ARCHIVE + '/' + n + '.bak', before[n])
    missing = {}
    for table in kit.EXTRA:
        name = kit.table(src, table).relative_to(src).as_posix()
        if name not in before:
            raw = (';'.join(kit.TABLES[table].split()) + '\r\n').encode('utf-8-sig')
            missing[table] = name
            add(name, hashlib.sha256(raw).hexdigest())
    changed = sorted(n for n in LEGACY if before[n] != incoming.get(n))
    print('1.5 → 2', kit.LANGUAGE, dest)
    print('Відмінні файли старого комплекту', ', '.join(changed) or '—')
    if not apply:
        print('Попередня перевірка. Нічого не записано.')
        return
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix='.upgrade-') as tmp:
        stage = Path(tmp)/'copy'
        stage.mkdir(mode=0o700)
        for n, h in before.items():
            target = stage/ARCHIVE/(n + '.bak') if n in archived else stage/n
            if h is None:
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                safe(src/n)
                shutil.copy2(src/n, target)
        for n in incoming:
            target = stage/n
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(kit.ROOT/n, target)
        for n, raw in markers.items():
            (stage/n).write_bytes(raw)
        for table in missing:
            kit.save(stage, table, [])
        history = dict(language=kit.LANGUAGE, schema=2, before=before, after=expected)
        (stage/MANIFEST).write_text(json.dumps(history, ensure_ascii=False, sort_keys=True), encoding='utf8')
        checksum = verify(stage)
        require(inventory(src) == before, 'Оригінал змінився під час переходу')
        publish(stage, dest)
    print('Створено перевірену копію', dest)
    return checksum


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', nargs='?', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if args.verify != (args.destination is None):
        parser.error('SOURCE DEST [--apply] | DEST --verify')
    try:
        if args.verify:
            verify(args.source)
        else:
            migrate(args.source, args.destination, args.apply)
    except (OSError, ValueError, KeyError, TypeError, csv.Error, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
