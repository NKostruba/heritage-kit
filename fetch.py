"""Download one approved volume. The queue is read-only."""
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
    # One request to a validated address. No proxy, cookies, redirects or second DNS lookup.
    records = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    for *_, address in records:
        ip = ipaddress.ip_address(address[0])
        if not ip.is_global or ip.is_multicast or getattr(ip, "ipv4_mapped", None):
            raise ValueError("Host resolves to a non-public or ambiguous address")
    family, kind, proto, _, addr = records[0]
    with socket.socket(family, kind, proto) as sock:
        sock.settimeout(45)
        sock.connect(addr)
        with closing(http.client.HTTPSConnection(host, timeout=45)) as conn:
            conn.sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            conn.request("GET", target, headers={"Connection": "close", "Accept": "application/pdf",
                                                 "User-Agent": "HeritageKit/1.0"})
            return conn.getresponse()  # HTTPResponse retains the file descriptor until close()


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
        raise ValueError("Invalid PDF size")
    digest = hashlib.sha256()
    size = 0
    tail = b""
    with part.open("xb") as out:
        while chunk := response.read(256 * 1024):
            if not size and not chunk.startswith(b"%PDF-"):
                raise ValueError("Missing PDF signature")
            size += len(chunk)
            if size > LIMIT:
                raise ValueError("PDF exceeds the 512 MiB limit")
            digest.update(chunk)
            tail = (tail + chunk)[-2048:]
            out.write(chunk)
        if length is not None and size != int(length):
            raise ValueError("Size differs from Content-Length")
        if not tail.rstrip().endswith(b"%%EOF"):
            raise ValueError("Missing PDF end marker")
        out.flush()
        os.fsync(out.fileno())
    return digest.hexdigest(), size


def fetch(root: Path, key: str, host: str) -> Path:
    """Pass the exact host approved independently of the CSV. Return the PDF path."""
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}", key) or re.fullmatch(
            r"(?i)CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", key):
        raise ValueError("Invalid volume key")
    host = host.lower()
    if not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]{0,62}\.)+[a-z]{2,63}", host):
        raise ValueError("Provide the exact domain without a protocol or port")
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
            raise ValueError("Expected one exact key with approved status")
        row = matches[0]
        url = row["url"]
        ref = row["archive_ref"].strip().casefold()
        if not ref or not row["page"].strip():
            raise ValueError("Check the archive reference and source page")
        if any(r is not row and (r["url"] == url or r["archive_ref"].strip().casefold() == ref)
               for r in rows):
            raise ValueError("Duplicate URL or archive reference. Check the queue")
        expected = (row.get("sha256") or "").strip().lower()
        if expected and not re.fullmatch("[0-9a-f]{64}", expected):
            raise ValueError("Invalid SHA-256 in the queue")
        if not url.isascii() or not url.isprintable() or " " in url or "\\" in url:
            raise ValueError("Provide a direct, encoded HTTPS URL")
        parsed = urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc.lower() != host or parsed.fragment:
            raise ValueError("Use the approved HTTPS host without a port or credentials")
        if any(p.name.casefold() in {pdf.name.casefold(), part.name.casefold(),
                                     pdf.name.casefold() + "ial"} for p in books.iterdir()):
            raise FileExistsError("A volume or partial download already exists. Check manually")
        if log.exists():
            with log.open(encoding="utf-8") as file:
                for line in file:
                    entry = json.loads(line)
                    if entry["host"] == host and entry.get("retry_at", 0) > time.time():
                        raise RuntimeError(f"HTTP 429. Wait until Unix timestamp {entry['retry_at']}")
                    if entry["status"] == "ok" and (entry["key"].casefold() == key.casefold()
                            or entry["url"] == url or entry["archive_ref"].casefold() == ref
                            or entry["sha256"] == expected):
                        raise RuntimeError("Document already logged. Compare copies")
        target = (parsed.path or "/") + ("?" + parsed.query if parsed.query else "")
        record("start", url=url, archive_ref=ref, page=row["page"])
        with closing(_open(host, target)) as response:
            if response.status == 429:
                retry = _retry(response.headers.get("Retry-After", ""))
                record("429", retry_at=retry)
                raise RuntimeError(f"HTTP 429. Wait until Unix timestamp {retry}")
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}. No redirects or retries")
            sha, size = _copy(response, part)
        if expected and expected != sha:
            raise ValueError("SHA-256 mismatch. Kept the .part file")
        for other in books.iterdir():
            if other.suffix.lower() == ".pdf" and other.stat().st_size == size:
                with other.open("rb") as file:
                    if hashlib.file_digest(file, "sha256").hexdigest() == sha:
                        raise RuntimeError(f"SHA-256 matches {other.name}. Kept the .part file")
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
