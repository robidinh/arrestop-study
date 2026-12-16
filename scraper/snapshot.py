"""
Napi mentés a GVH Árfigyelőről.

Két forrást ment:
  - az oldal saját API-ja: termék x lánc árak, az akciós ár külön
  - a hivatalos napi Excel: láncon belüli min/max ár, akció nincs benne

Meglévő fájlt nem ír felül, naponta többször is futtatható.
"""
import datetime as dt
import gzip
import hashlib
import io
import json
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
API = "https://arfigyelo.gvh.hu/api/"
EXCEL = "https://cdnarfigyeloprodweu.azureedge.net/excel/arfigyelo_napi_termekadatok.xlsx"
PAGE = 48  # ennél többet egyszerre nem ad vissza
PAUSE = 0.3


def download(url, tries=4):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (arfigyelo kutatas)"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def get_json(path):
    time.sleep(PAUSE)
    return json.loads(download(API + path))


def save_api():
    day = RAW / dt.date.today().isoformat()
    target = day / "api.json.gz"
    if target.exists():
        print("API: a mai mentés már megvan")
        return

    tree = get_json("categories")["categories"]
    products = {}
    short = []
    for group in tree:
        for cat in group["categoryNodes"]:
            got, offset, count = set(), 0, 1
            while offset < count:
                r = get_json(f"products-by-category/{cat['id']}?limit={PAGE}&offset={offset}")
                count = r["count"]
                if not r["products"]:
                    break
                for p in r["products"]:
                    products[p["id"]] = p
                    got.add(p["id"])
                offset += PAGE
            if len(got) < 0.98 * count:
                short.append(f"{cat['name']}: {len(got)}/{count}")

    if not products:
        raise RuntimeError("üres válasz az API-tól")

    day.mkdir(parents=True, exist_ok=True)
    data = {
        "saved_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "categories": tree,
        "incomplete": short,
        "products": list(products.values()),
    }
    tmp = target.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    tmp.rename(target)
    print(f"API: {len(products)} termék -> {day.name}")
    if short:
        print("hiányos kategóriák:", "; ".join(short))


def excel_date(content):
    # a munkalap neve pl. "Napi feltöltések - 2026-11-24"
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        xml = z.read("xl/workbook.xml").decode("utf-8")
    return re.search(r'name="[^"]*?(\d{4}-\d{2}-\d{2})"', xml).group(1)


def save_excel():
    content = download(EXCEL)
    day = RAW / excel_date(content)
    day.mkdir(parents=True, exist_ok=True)

    md5 = hashlib.md5(content).hexdigest()
    old = list(day.glob("*.xlsx"))
    if any(hashlib.md5(f.read_bytes()).hexdigest() == md5 for f in old):
        print(f"Excel: nincs újabb ({day.name})")
    else:
        # ha ugyanarra a napra javított fájl jön, külön néven marad meg
        suffix = f"_v{len(old) + 1}" if old else ""
        (day / f"arfigyelo_napi_termekadatok{suffix}.xlsx").write_bytes(content)
        print(f"Excel: {day.name} mentve")

    age = (dt.date.today() - dt.date.fromisoformat(day.name)).days
    if age > 3:
        print(f"FIGYELEM: az Excel {age} napja nem frissült")


def main():
    failed = False
    for step in (save_api, save_excel):
        try:
            step()
        except Exception as e:
            print(f"HIBA ({step.__name__}): {e!r}")
            failed = True
    sys.exit(failed)


if __name__ == "__main__":
    main()
