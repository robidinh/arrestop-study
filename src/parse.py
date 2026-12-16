"""
Nyers mentések -> napi táblák.

  data/processed/api/NAP.csv.gz     ebből készül a panel
  data/processed/excel/NAP.csv.gz   ellenőrzéshez és a 2025.03.13-i bázishoz
"""
import argparse
import gzip
import json

import pandas as pd

from config import BASELINE_XLSX, PROCESSED, RAW

EXCEL_COLS = {
    "Termék azonosító": "product_id",
    "Termék név": "product_name",
    "Kategória azonosító": "category_id",
    "Kategória név": "category",
    "Üzletlánc név": "retailer",
    "Egység": "unit",
    "Kiszerelés": "size",
    "Minimum ár": "price_min",
    "Maximum ár": "price_max",
    "Hány boltban elérhető": "n_shops",
}


def leaf_categories(nodes):
    """Útvonal -> (id, név), csak a legalsó szint."""
    out = {}
    for n in nodes:
        if n["categoryNodes"]:
            out.update(leaf_categories(n["categoryNodes"]))
        else:
            out[n["path"]] = (n["id"], n["name"])
    return out


def parse_api(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        data = json.load(f)
    cats = leaf_categories(data["categories"])

    rows = []
    for p in data["products"]:
        cat_id, cat = cats.get(p["categoryPath"], (None, None))
        for store in p["pricesOfChainStores"]:
            normal = [x["amount"] for x in store["prices"] if x["type"] == "NORMAL"]
            # a hűségkártyás ár nem jár mindenkinek, az nem számít akciónak
            disc = [x["amount"] for x in store["prices"] if x["type"] == "DISCOUNTED"]
            rows.append({
                "product_id": p["id"],
                "product_name": p["name"].strip(),
                "category_id": cat_id,
                "category": cat,
                "retailer": store["name"],
                "unit": p["unit"],
                "size": p["packaging"],
                "price": min(normal) if normal else None,
                "price_discount": min(disc) if disc else None,
                "same_everywhere": store["priceSameEverywhere"],
                "types": "+".join(sorted({x["type"] for x in store["prices"]})),
            })
    return pd.DataFrame(rows)


def parse_excel(path):
    df = pd.read_excel(path, dtype=str)[list(EXCEL_COLS)].rename(columns=EXCEL_COLS)
    for c in ["price_min", "price_max", "n_shops"]:
        df[c] = pd.to_numeric(df[c].str.replace(",", "."))
    df["product_name"] = df["product_name"].str.strip()
    return df


def save(df, source, day):
    target = PROCESSED / source / f"{day}.csv.gz"
    target.parent.mkdir(parents=True, exist_ok=True)
    df.insert(0, "date", day)
    df.to_csv(target, index=False)
    print(f"{source} {day}: {len(df)} sor")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="a kész napokat is újracsinálja")
    force = ap.parse_args().force

    def todo(source, day):
        return force or not (PROCESSED / source / f"{day}.csv.gz").exists()

    for day in sorted(d for d in RAW.iterdir() if d.is_dir()):
        api = day / "api.json.gz"
        if api.exists() and todo("api", day.name):
            save(parse_api(api), "api", day.name)
        # több változatnál az utolsó az érvényes
        xlsx = sorted(day.glob("*.xlsx"), key=lambda f: (len(f.name), f.name))
        if xlsx and todo("excel", day.name):
            save(parse_excel(xlsx[-1]), "excel", day.name)

    if BASELINE_XLSX.exists() and todo("excel", "2025-03-13"):
        save(parse_excel(BASELINE_XLSX), "excel", "2025-03-13")


if __name__ == "__main__":
    main()
