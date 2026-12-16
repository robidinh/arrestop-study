"""
Napi táblák -> panel (termék x lánc x nap).

Az árrésstop nem csak a kategóriától, hanem a lánctól is függ: az élelmiszeres
lista az élelmiszerláncokra, a drogériás a drogériákra vonatkozik. A treated
ezért csak akkor 1, ha a kategória és a lánc is érintett.
"""
import sys

import numpy as np
import pandas as pd

from config import CAP_END_DATE, DRUGSTORES, PROCESSED, REFERENCE


def main():
    files = sorted((PROCESSED / "api").glob("*.csv.gz"))
    if not files:
        sys.exit("Nincs napi tábla, előbb: python src/parse.py")
    types = {"product_id": str, "size": str}
    df = pd.concat([pd.read_csv(f, dtype=types) for f in files], ignore_index=True)
    df["date"] = pd.to_datetime(df["date"])

    cats = pd.read_csv(REFERENCE / "categories.csv")
    df = df.merge(cats[["category_id", "section", "cap_group", "cap_start"]], on="category_id", how="left")
    missing = df.loc[df["cap_group"].isna(), "category"].unique()
    if len(missing):
        print(f"Besorolatlan kategóriák, kimaradnak: {list(missing)}")
    n = len(df)
    df = df[df["cap_group"].notna() & (df["cap_group"] != "unclear") & (df["price"] > 0)].copy()
    print(f"Kimaradt {n - len(df)} sor (nem egyértelmű kategória vagy nincs ár)")

    df["drugstore"] = df["retailer"].isin(DRUGSTORES).astype(int)
    df["treated"] = (
        ((df["cap_group"] == "food") & (df["drugstore"] == 0))
        | ((df["cap_group"] == "drug") & (df["drugstore"] == 1))
    ).astype(int)

    # amit a vevő ténylegesen fizet
    df["price_paid"] = df[["price", "price_discount"]].min(axis=1)
    df["log_price"] = np.log(df["price"])
    df["log_price_paid"] = np.log(df["price_paid"])
    df["pid_ret"] = df["product_id"] + "|" + df["retailer"]
    if CAP_END_DATE:
        df["event_day"] = (df["date"] - pd.Timestamp(CAP_END_DATE)).dt.days

    df.to_csv(PROCESSED / "panel.csv.gz", index=False)
    print(f"Panel: {len(df)} sor, {df['pid_ret'].nunique()} termék x lánc, {df['date'].nunique()} nap")
    print(df.groupby(["section", "drugstore", "treated"])["pid_ret"].nunique().to_string())


if __name__ == "__main__":
    main()
