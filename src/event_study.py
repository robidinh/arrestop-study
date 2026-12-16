"""
Eseményvizsgálat az árrésstop megszűnése körül.

  log(ár) = termék x lánc FE + nap FE + szum b_k * kezelt * 1[nap = k] + e

Két minta:
  elelmiszer  élelmiszerláncok, árrésstopos kategóriák a többihez képest
  drogeria    drogériás lista termékei, drogériák az élelmiszerláncokhoz képest
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyfixest as pf

from config import CAP_END_DATE, OUTPUTS, PROCESSED, WINDOW


def pct(x):
    return 100 * (np.exp(x) - 1)


def samples(df):
    yield "elelmiszer", df[(df["section"] == "food") & (df["drugstore"] == 0)]
    yield "drogeria", df[df["cap_group"] == "drug"]


def did(df, outcome):
    df = df.assign(treat_post=df["treated"] * (df["event_day"] >= 0))
    m = pf.feols(f"{outcome} ~ treat_post | pid_ret + date", data=df, vcov={"CRV1": "category_id"})
    return m.tidy().loc["treat_post"]


def daily_effects(df):
    # ha az előző napi mentés kimaradt, az utolsó meglévő nap a viszonyítás
    ref = int(df.loc[df["event_day"] < 0, "event_day"].max())
    m = pf.feols(f"log_price ~ i(event_day, treated, ref={ref}) | pid_ret + date",
                 data=df, vcov={"CRV1": "category_id"})
    t = m.tidy()[["Estimate", "Std. Error", "2.5%", "97.5%"]].reset_index()
    t["event_day"] = t["Coefficient"].str.extract(r"(-?\d+)", expand=False).astype(int)
    zero = pd.DataFrame([{"event_day": ref, "Estimate": 0.0, "2.5%": 0.0, "97.5%": 0.0}])
    return pd.concat([t, zero]).sort_values("event_day")


def plot(t, name):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.fill_between(t["event_day"], pct(t["2.5%"]), pct(t["97.5%"]), alpha=0.25)
    ax.plot(t["event_day"], pct(t["Estimate"]), marker="o", ms=3)
    ax.axhline(0, color="grey", lw=0.8)
    ax.axvline(-0.5, color="black", ls="--", lw=0.8)
    ax.set_xlabel("Napok az árrésstop megszűnéséhez képest")
    ax.set_ylabel("Eltérés a kontrollhoz képest (%)")
    fig.tight_layout()
    fig.savefig(OUTPUTS / f"event_study_{name}.png", dpi=200)
    plt.close(fig)


def main():
    if not CAP_END_DATE:
        sys.exit("Előbb a CAP_END_DATE kell a src/config.py-ba.")
    df = pd.read_csv(PROCESSED / "panel.csv.gz", dtype={"product_id": str, "size": str},
                     parse_dates=["date"])
    # itt számoljuk, hogy a dátum beírása után ne kelljen újraépíteni a panelt
    df["event_day"] = (df["date"] - pd.Timestamp(CAP_END_DATE)).dt.days
    df = df[df["event_day"].between(*WINDOW)]
    if not ((df["event_day"] < 0).any() and (df["event_day"] >= 0).any()):
        sys.exit("Nincs adat a kivezetés előttről és utánról is.")
    OUTPUTS.mkdir(exist_ok=True)

    rows = []
    for name, d in samples(df):
        for outcome in ["log_price", "log_price_paid"]:
            est = did(d, outcome)
            rows.append({"minta": name, "ar": outcome, "hatas_pct": pct(est["Estimate"]),
                         "also": pct(est["2.5%"]), "felso": pct(est["97.5%"]), "n": len(d)})
        t = daily_effects(d)
        t.to_csv(OUTPUTS / f"event_study_{name}.csv", index=False)
        plot(t, name)

    res = pd.DataFrame(rows)
    res.to_csv(OUTPUTS / "did.csv", index=False)
    print(res.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
