"""
wp_agro_v7_classes.py  --  round v7, V7-00 panel B: product classifications in HS 2007, one row per code
========================================================================================================

    WP_HS07=1 WP_YEARS=2012-2018 python wp_agro_v7_classes.py

Rule of especificaciones_estimaciones_v7_2026-11-30, Part A, step 2. A classification whose source is in HS 2007 is used
directly. One in another revision is taken to HS 2007 code by code: for each HS 2007 code, every source code linked to it
in the UNSD correlation table (HS 2017 x HS 2007 in data/raw/unsd; HS 2012 x HS 2007 in data/raw/external/v7_downloads/
unsd). One linked code: the HS 2007 code inherits its value. Several: continuous variables take the simple average,
categorical ones the most frequent category, ties to the code with the largest world trade in the source revision (BACI
through the OEC: HS 2017 2018-2024, HS 2012 not needed). Cuts derived from a continuous variable are recomputed on the
HS 2007 variable (here: the High / Low capital intensity of each product, against the ratio of its stage).

Writes data/intermediate/wp_hs07/hs6_agro_classification.parquet with the columns of the HS 2017 table of
wp_agro_classification.py (read by wp_agro_v4_data.py), and hs6_agro_classification_rule.parquet, one row per column
converted: source, revision, products that inherit one code, products that average or mix several, coverage.

Type of production (wp_agro_croptype.crop_type) is defined by HS heading and chapter: it is applied to the HS 2007 codes
directly.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

os.environ["WP_HS07"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wp_common as W  # noqa: E402

assert W.HS07 and W.YEAR_WINDOW == (2012, 2018), "run with WP_HS07=1 WP_YEARS=2012-2018"
SRC17 = W.INT / "wp" / "hs6_agro_classification.parquet"          # the HS 2017 table of round v4-v6
OUT = W.WP_INT / "hs6_agro_classification.parquet"
RULE = W.WP_INT / "hs6_agro_classification_rule.parquet"
OEC6 = W.ROOT / "data" / "raw" / "external" / "v6_downloads" / "oec"


# ---------------------------------------------------------------------------------------------------------------------
# links and weights
# ---------------------------------------------------------------------------------------------------------------------
def links(rev: int) -> pd.DataFrame:
    """hs07, src: every HS 2007 code with the codes of revision `rev` linked to it by UNSD."""
    if rev == 2017:
        c = W.hs_correlation(2007).rename(columns={"old": "hs07", "h17": "src"})
    elif rev == 2012:
        c = pd.read_csv(W.UNSD7 / "HS2012toHS2007_correlation.csv", dtype=str, skiprows=3, header=None,
                        names=["src", "ex", "hs07", "rel"])
    else:
        raise ValueError(rev)
    c = c[c["src"].str.fullmatch(r"\d{6}", na=False) & c["hs07"].str.fullmatch(r"\d{6}", na=False)]
    return c[["hs07", "src"]].drop_duplicates()


_WORLD: dict = {}


def world_trade(rev: int) -> pd.Series:
    """World trade by code in the source revision, for ties (BACI HS 2017 agriculture, 2018-2024, through the OEC)."""
    if rev in _WORLD:
        return _WORLD[rev]
    tot = pd.Series(dtype=float)
    if rev == 2017:
        for y in range(2018, 2025):
            a = pd.DataFrame(json.load(open(OEC6 / f"baci17_agri_{y}.json"))["data"])
            a["hs"] = (a["HS6 ID"].astype(int) % 1_000_000).astype(str).str.zfill(6)
            tot = tot.add(a.groupby("hs")["Trade Value"].sum(), fill_value=0)
    _WORLD[rev] = tot
    return tot


def to_hs07(src: pd.DataFrame, key: str, rev: int, cont: list[str], cat: list[str], codes07: pd.Index,
            label: str = "") -> tuple[pd.DataFrame, list[dict]]:
    """Take the columns of `src` (one row per code of revision `rev`, code in `key`) to the HS 2007 codes `codes07`."""
    L = links(rev)
    L = L[L["hs07"].isin(codes07)]
    s = src.drop_duplicates(key).set_index(key)
    w = world_trade(rev)
    out = pd.DataFrame(index=pd.Index(sorted(codes07), name="hs"))
    rep = []
    for col in cont + cat:
        if col not in s:
            continue
        x = L.assign(val=L["src"].map(s[col]))
        x = x[x["val"].notna() & (x["val"].astype(str) != "")]
        n_lnk = x.groupby("hs07")["src"].nunique()
        if col in cont:
            v = x.assign(val=pd.to_numeric(x["val"], errors="coerce")).groupby("hs07")["val"].mean()
            mixed = x.groupby("hs07")["val"].nunique()
        else:
            def pick(g):
                cnt = g["val"].value_counts()
                top = list(cnt[cnt == cnt.max()].index)
                if len(top) == 1:
                    return top[0]
                ww = g.assign(w=g["src"].map(w).fillna(0)).groupby("val")["w"].max()
                return max(top, key=lambda t: ww.get(t, 0))
            v = x.groupby("hs07").apply(pick) if len(x) else pd.Series(dtype=object)
            mixed = x.groupby("hs07")["val"].nunique()
        out[col] = v
        ok = out[col].notna()
        rep.append({"Column": col, "Source": label, "Source revision": f"HS {rev}",
                    "How": "simple average" if col in cont else "most frequent category (ties: largest world trade)",
                    "HS 2007 products": len(out), "with a value": int(ok.sum()),
                    "inherit a single source code": int((n_lnk == 1).sum()),
                    "average or mix several source codes": int((n_lnk > 1).sum()),
                    "of which with different values": int((mixed > 1).sum())})
    return out.reset_index(), rep


# ---------------------------------------------------------------------------------------------------------------------
# the agricultural classification table in HS 2007
# ---------------------------------------------------------------------------------------------------------------------
def products07() -> pd.DataFrame:
    d = W.scope_filter(W.mne_flags(W.build_cube()), "agro")
    d = d[d["value"] > 0]
    y = pd.to_numeric(d["year"]) == 2018
    g = d.groupby("hs07_6d").agg(v=("value", "sum"))
    g["v18"] = d[y].groupby("hs07_6d")["value"].sum()
    g["v18_mne"] = d[y & (d["owner_type"] != "local")].groupby("hs07_6d")["value"].sum()
    g = g.fillna({"v18": 0.0, "v18_mne": 0.0})
    g["mne18"] = np.where(g["v18"] > 0, 100 * g["v18_mne"] / g["v18"].replace(0, np.nan), np.nan)
    return g.rename_axis("hs").reset_index()


def descriptions() -> pd.Series:
    pc = pd.read_stata(W.F_PRODCHAR, columns=["hs07_6d", "hs2007productdescription"])
    pc["hs"] = pc["hs07_6d"].astype(str).str.zfill(6)
    d = pc.drop_duplicates("hs").set_index("hs")["hs2007productdescription"]
    la = pd.read_stata(W.RAW / "lall2000_hs2007.dta", columns=["hs07_6d", "hs6_description"])
    la["hs"] = la["hs07_6d"].astype(str).str.zfill(6)
    return d.combine_first(la.drop_duplicates("hs").set_index("hs")["hs6_description"])


def stage_ratios() -> dict:
    import wp_agro_capital as K
    c = K.census()
    farm = c.loc[K.FARM_KL_ROWS, ["mach", "workers"]]
    n = K.nber()
    return {"Farm": farm["mach"].sum() / farm["workers"].sum() / 1e3, "Processing": n["equip"].sum() / n["emp"].sum()}


def build() -> tuple[pd.DataFrame, pd.DataFrame]:
    import wp_agro_croptype as C
    p = products07()
    t17 = pd.read_parquet(SRC17)
    cont = ["u_kl", "c_kl"]
    cat = ["u_stage", "u_source", "u_source_label", "u_naics", "u_cpc", "u_isic", "c_stage", "c_source", "c_source_label",
           "c_naics"]
    t, rep = to_hs07(t17, "hs", 2017, cont, cat, pd.Index(p["hs"]), "classification table of rounds v4-v6 (HS 2017)")
    t = p.merge(t, on="hs", how="left")
    t["description"] = t["hs"].map(descriptions())
    t["description"] = t["description"].fillna(pd.Series(W.hs6_desc_fallback(t["hs"]).values, index=t.index))
    t["hs4"] = t["hs"].str[:4]
    t["fao_type"] = C.crop_type(t["hs"]).values
    rep.append({"Column": "fao_type", "Source": "wp_agro_croptype.crop_type (FAO groups by HS heading)",
                "Source revision": "HS heading", "How": "applied to the HS 2007 codes directly", "HS 2007 products": len(t),
                "with a value": int(t["fao_type"].notna().sum()), "inherit a single source code": np.nan,
                "average or mix several source codes": 0, "of which with different values": 0})
    R = stage_ratios()
    for pfx in ("u", "c"):
        st = t[f"{pfx}_stage"].fillna("Not classified")
        t[f"{pfx}_stage"] = st
        thr = st.map(R)
        t[f"{pfx}_ci"] = np.select([~st.isin(["Farm", "Processing"]) | t[f"{pfx}_kl"].isna(), t[f"{pfx}_kl"] > thr],
                                   ["Not classified", "High"], "Low")
        t[f"{pfx}_tx"] = np.where(t[f"{pfx}_ci"] == "Not classified", "Not classified",
                                  t["fao_type"].astype(str) + ", " + pd.Series(t[f"{pfx}_ci"]).str.lower())
    t["u_source"] = t["u_source"].fillna("")
    t["same"] = np.where((t["u_ci"] == t["c_ci"]) & (t["u_stage"] == t["c_stage"]), "Yes", "No")
    t["hs07_6d"] = t["hs"]
    t["reported"] = ""
    t["stage"], t["capital_intensity"], t["kl"], t["type_x_capital"] = t["u_stage"], t["u_ci"], t["u_kl"], t["u_tx"]
    assert t["hs"].is_unique
    return t, pd.DataFrame(rep).assign(ratios=json.dumps({k: round(v, 3) for k, v in R.items()}))


def main() -> None:
    t, rep = build()
    t.to_parquet(OUT, index=False)
    rep.to_parquet(RULE, index=False)
    V = t["v"].sum()
    print(f"HS 2007 agricultural products: {len(t)}; value 2012-2018 {V / 1e9:,.1f} bn")
    print(rep.to_string(index=False))
    print(pd.crosstab(t["fao_type"], t["u_stage"] + " " + t["u_ci"]).to_string())
    print("stage x ci share of exports (%):", (t.groupby(["u_stage", "u_ci"])["v"].sum() / V * 100).round(1).to_dict())


if __name__ == "__main__":
    main()
