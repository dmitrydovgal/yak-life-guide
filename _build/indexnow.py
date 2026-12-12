"""Повідомляє IndexNow (Bing, Yandex та інші; Google участі не бере) про нові й змінені сторінки.

Запускати після деплою, коли зміни вже на сайті:
    python _build/indexnow.py                     # адреси з найсвіжішою датою lastmod у sitemap.xml
    python _build/indexnow.py --since 2026-12-07  # усе, що змінювалося з цієї дати
    python _build/indexnow.py --all               # увесь sitemap (лише після першого підключення)
    python _build/indexnow.py --dry-run           # показати список, нічого не надсилати
"""
import argparse
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOST = "yak-guide.com"
# Ключ IndexNow публічний за задумом: файл <ключ>.txt у корені сайту підтверджує право власності.
KEY = "84a1fb0f38e9bfaded0dc6980a8f3da7"
KEY_URL = f"https://{HOST}/{KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
BATCH = 10000  # максимум адрес в одному запиті за протоколом
AGENT = "indexnow-client"


def sitemap_entries():
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(ROOT / "sitemap.xml")
    return [(u.findtext("s:loc", "", ns), u.findtext("s:lastmod", "", ns))
            for u in tree.getroot().findall("s:url", ns)]


def fetch(req):
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "replace")


def main():
    p = argparse.ArgumentParser(description="Надіслати адреси в IndexNow")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--since", metavar="YYYY-MM-DD")
    g.add_argument("--all", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    if a.since and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.since):
        sys.exit("Дата має бути у форматі YYYY-MM-DD")

    entries = sitemap_entries()
    since = "" if a.all else a.since or max(d for _, d in entries)
    urls = [u for u, d in entries if d >= since]
    print(f"Адрес до надсилання: {len(urls)}" + (f" (lastmod від {since})" if since else ""))

    if a.dry_run:
        print("\n".join(urls[:20]))
        if len(urls) > 20:
            print(f"... і ще {len(urls) - 20}")
        return
    if not urls:
        return

    # Поки файл ключа не задеплоєний, пошуковики відхилять запит, тож перевіряємо заздалегідь.
    try:
        _, body = fetch(urllib.request.Request(KEY_URL, headers={"User-Agent": AGENT}))
    except urllib.error.URLError as e:
        sys.exit(f"Файл ключа недоступний ({KEY_URL}): {e}. Спочатку задеплойте сайт.")
    if body.strip() != KEY:
        sys.exit(f"Вміст {KEY_URL} не збігається з ключем")

    for i in range(0, len(urls), BATCH):
        data = json.dumps({"host": HOST, "key": KEY, "keyLocation": KEY_URL,
                           "urlList": urls[i:i + BATCH]}).encode()
        req = urllib.request.Request(ENDPOINT, data=data, headers={
            "Content-Type": "application/json; charset=utf-8", "User-Agent": AGENT})
        try:
            status, _ = fetch(req)
        except urllib.error.HTTPError as e:
            sys.exit(f"IndexNow відхилив запит: {e.code} {e.read().decode('utf-8', 'replace')}")
        # 200 — прийнято, 202 — прийнято, ключ ще перевіряється
        print(f"Надіслано {len(urls[i:i + BATCH])}: HTTP {status}")


if __name__ == "__main__":
    main()
