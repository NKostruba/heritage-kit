"""Завантаження однієї погодженої книги. Черга доступна тільки для читання."""
import csv
import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
import ssl
import time
from contextlib import closing
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

LIMIT = 512 * 1024**2


def _open(host, target):
    # Один запит на перевірену адресу, без проксі, cookies, редиректів та повторного DNS.
    records = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    for *_, address in records:
        ip = ipaddress.ip_address(address[0])
        if not ip.is_global or ip.is_multicast or getattr(ip, "ipv4_mapped", None):
            raise ValueError("Хост має непублічну або неоднозначну адресу")
    family, kind, proto, _, addr = records[0]
    with socket.socket(family, kind, proto) as sock:
        sock.settimeout(45)
        sock.connect(addr)
        with closing(http.client.HTTPSConnection(host, timeout=45)) as conn:
            conn.sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            conn.request("GET", target, headers={"Connection": "close", "Accept": "application/pdf",
                                                 "User-Agent": "HeritageKit/1.0"})
            return conn.getresponse()  # HTTPResponse утримує файловий дескриптор до close()


def _retry(value):
    try:
        if value.isdigit():
            return int(time.time()) + max(60, int(value)) + 1
        return max(int(time.time()) + 60, int(parsedate_to_datetime(value).timestamp()) + 1)
    except (ValueError, TypeError, OverflowError, OSError):
        return int(time.time()) + 3600


def _copy(response, part):
    length = response.headers.get("Content-Length")
    if length is not None and not 0 < int(length) <= LIMIT:
        raise ValueError("Неприпустимий розмір PDF")
    digest = hashlib.sha256()
    size = 0
    tail = b""
    with part.open("xb") as out:
        while chunk := response.read(256 * 1024):
            if not size and not chunk.startswith(b"%PDF-"):
                raise ValueError("Немає сигнатури PDF")
            size += len(chunk)
            if size > LIMIT:
                raise ValueError("Перевищено ліміт 512 МіБ")
            digest.update(chunk)
            tail = (tail + chunk)[-2048:]
            out.write(chunk)
        if length is not None and size != int(length):
            raise ValueError("Розмір відрізняється від Content-Length")
        if not tail.rstrip().endswith(b"%%EOF"):
            raise ValueError("Немає завершення PDF")
        out.flush()
        os.fsync(out.fileno())
    return digest.hexdigest(), size


def fetch(root: Path, key: str, host: str) -> Path:
    """host — точне доменне ім’я, погоджене окремо від CSV. Повертає шлях до PDF."""
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}", key) or re.fullmatch(
            r"(?i)CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", key):
        raise ValueError("Невірний ключ книги")
    host = host.lower()
    if not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]{0,62}\.)+[a-z]{2,63}", host):
        raise ValueError("Потрібне точне доменне ім’я без протоколу і порту")
    archives = root / "07_Archives"
    books = root / "05_Documents" / "archive-books"
    books.mkdir(parents=True, exist_ok=True)
    pdf = books / (key + ".pdf")
    part = books / (key + ".pdf.part")
    lock = archives / "fetch.lock"
    log = archives / "fetch.jsonl"

    def record(status, **extra):
        data = dict(time=datetime.now(timezone.utc).isoformat(), key=key, host=host,
                    status=status, **extra)
        with log.open("a", encoding="utf-8") as file:
            print(json.dumps(data, ensure_ascii=False), file=file)

    lock.touch(exist_ok=False)
    try:
        with (archives / "queue.csv").open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file, delimiter=";"))
        matches = [r for r in rows if r["key"].casefold() == key.casefold()]
        if len(matches) != 1 or matches[0]["key"] != key or matches[0]["status"] != "approved":
            raise ValueError("Потрібен один точний ключ зі статусом approved")
        row = matches[0]
        url = row["url"]
        ref = row["archive_ref"].strip().casefold()
        if not ref or not row["page"].strip():
            raise ValueError("Уточніть шифр та сторінку джерела")
        if any(r is not row and (r["url"] == url or r["archive_ref"].strip().casefold() == ref)
               for r in rows):
            raise ValueError("Повтор URL або шифру. Звірте чергу")
        expected = (row.get("sha256") or "").strip().lower()
        if expected and not re.fullmatch("[0-9a-f]{64}", expected):
            raise ValueError("Невірний SHA-256 у черзі")
        if not url.isascii() or not url.isprintable() or " " in url or "\\" in url:
            raise ValueError("Потрібна закодована пряма адреса HTTPS")
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc.lower() != host or parsed.fragment:
            raise ValueError("URL має вести на погоджений HTTPS-хост без порту та облікових даних")
        if any(p.name.casefold() in {pdf.name.casefold(), part.name.casefold(),
                                     pdf.name.casefold() + "ial"} for p in books.iterdir()):
            raise FileExistsError("Книга або частковий файл уже існує. Звірте вручну")
        if log.exists():
            with log.open(encoding="utf-8") as file:
                for line in file:
                    entry = json.loads(line)
                    if entry["host"] == host and entry.get("retry_at", 0) > time.time():
                        raise RuntimeError(f"HTTP 429. Чекати до Unix UTC {entry['retry_at']}")
                    if entry["status"] == "ok" and (entry["key"].casefold() == key.casefold()
                            or entry["url"] == url or entry["archive_ref"].casefold() == ref
                            or entry["sha256"] == expected):
                        raise RuntimeError("У журналі вже є цей документ. Звірте копії")
        target = (parsed.path or "/") + ("?" + parsed.query if parsed.query else "")
        record("start", url=url, archive_ref=ref, page=row["page"])
        with closing(_open(host, target)) as response:
            if response.status == 429:
                retry = _retry(response.headers.get("Retry-After", ""))
                record("429", retry_at=retry)
                raise RuntimeError(f"HTTP 429. Чекати до Unix UTC {retry}")
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}. Переходів і повторів немає")
            sha, size = _copy(response, part)
        if expected and expected != sha:
            raise ValueError("SHA-256 не збігається. Збережено .part")
        for other in books.iterdir():
            if other.suffix.lower() == ".pdf" and other.stat().st_size == size:
                with other.open("rb") as file:
                    if hashlib.file_digest(file, "sha256").hexdigest() == sha:
                        raise RuntimeError(f"Збіг SHA-256 з {other.name}. Збережено .part")
        if os.name == "nt":
            part.rename(pdf)
        else:
            os.link(part, pdf)
            part.unlink()
        record("ok", url=url, archive_ref=ref, page=row["page"], sha256=sha, size=size)
        return pdf
    except Exception as exc:
        record("error", reason=type(exc).__name__)
        raise
    finally:
        lock.unlink()
