"""
wp_agro_v7_events.py  --  stacks and cell variables of round v7 (especificaciones_estimaciones_v7_2026-11-30)
============================================================================================================

    WP_HS07=1 WP_YEARS=2012-2018 python wp_agro_v7_events.py     (after wp_agro_v6_events.py on the HS 2007 base)

Starts from the v6 panels of the HS 2007 base (data/intermediate/wp_hs07/v6/ev6_<A|B>_panel.parquet and ev6_cells_*) and adds:
  inRp        R+(g) = R(g) plus X_u,g > 0 (Part A, symmetric rule). Treated cells meet it by definition.
  inRp (plc)  in the placebo stacks (event at g - 3, cohorts 2017 and 2018): X > 0 in g - 5, g - 4 and g - 3, both groups.
  NEWL_h      A: local firms new to the HS4 heading from the origin (no HS6 of the heading exported in any earlier year since 2012).
  NEWL_inc,   B: new local exporters of the odp cell that already exported p from o to another destination in an earlier year
  NEWL_newp      (NEWL_inc) or did not (NEWL_newp). They add up to NEWL.
  dgroup      B, treated cells: destination of the entrant MNE: "parent country" (Dhome), "served by the group" (Dgrp: the
              group exported to d from another of the nine origins before g, d not the parent country), "rest".
  hi_d, lac_d B: high-income destination (WB_Income_group.dta) and Latin America and the Caribbean.
  cuts        high_PCI (C1), cx_t13 (C3), type, rauch_bin_lib, stage_KL, hs_chg, FIELD, high_PCI4O, from classes_v6 (HS 2007).
  ring        A: ring_NL, ring_NEWL = NL and NEWL summed over the other HS6 of the same heading and origin (V6-19); ring_single = 1
              when the heading has a single treated HS6 in the window.
  decomposition A: NEWL_denovo, NEWL_div, NEWL_div_hs4, NEWL_div_other, NEWL_persist, NEWL_oneoff, NEWL_samedest,
              NEWL_otherdest (V6-20), from the new-exporter flags of v6.
  second MNE  A: treated = N = 1 in g - 2 and g - 1 and N >= 2 in g (first such g, 2014-2018); controls = exactly one MNE in
              every year of the stack (V6-21).
  last leaves A: treated = N >= 1 in g - 2 and g - 1, N = 0 in g and g + 1 (2014-2017); controls = an MNE in every year of the
              stack (V6-30).
  R0 panel    A: the v5 panel (ev5_A) with g_r0 = cohort 2014-2018 of the cells at risk, 0 never treated (V7-11, type a).

Writes data/intermediate/wp_hs07/v7/: ev7_A_stk.dta, ev7_A_plc.dta, ev7_B_stk.dta, ev7_B_plc.dta, ev7_A_sec.dta,
ev7_A_last.dta, r0/ev5_A.dta, ev7_universe.pkl (V7-00 C, V7-01 points 7 and 8, V7-04), ev7_B_newfirms.parquet (V7-09 F).
"""
from __future__ import annotations

import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

os.environ["WP_HS07"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wp_common as W  # noqa: E402
import wp_agro_v6_events as E6  # noqa: E402

assert W.HS07 and W.YEAR_WINDOW == (2012, 2018)
V4, V5, V6 = W.WP_INT / "v4", W.WP_INT / "v5", W.WP_INT / "v6"
V7 = W.WP_INT / "v7"
COH = E6.COH
CUTS = ["high_PCI", "cx_t13", "type", "rauch_bin_lib", "stage_KL", "hs_chg", "high_PCI4O", "high_PCI6", "stage", "KLhi_s"]


def wide(p: pd.DataFrame, v: str) -> pd.DataFrame:
    return p.pivot(index="cell", columns="year", values=v)


def add_rules(st: pd.DataFrame, X: pd.DataFrame, placebo: bool) -> pd.DataFrame:
    """inRp for each cell and stack."""
    rows = []
    for g in st["stack"].unique():
        if placebo:
            ok = (X[g - 2] > 0) & (X[g - 1] > 0) & (X[g] > 0)
        else:
            ok = (X[g - 2] > 0) & (X[g - 1] > 0) & (X[g] > 0)
        rows.append(pd.DataFrame({"cell": ok.index, "stack": g, "rp": ok.astype(int).values}))
    r = pd.concat(rows)
    st = st.merge(r, on=["cell", "stack"], how="left")
    if placebo:
        st["inRp"] = st["rp"].fillna(0).astype(int)
    else:
        # treated cells meet R+(g) whenever they meet R(g) (the MNE exports in g); controls need X > 0 in g
        st["inRp"] = np.where(st["treat"] == 1, st["inR"], st["inR"] * st["rp"].fillna(0)).astype(int)
    return st.drop(columns="rp")


def newl_h(a: pd.DataFrame) -> pd.DataFrame:
    """A: local firms that export p in t and exported no HS6 of the heading from the origin in any earlier year."""
    loc = a[~a["mne"]]
    fp = loc.groupby(["country_orig", "hs", "firm"])["year"].min().rename("yp").reset_index()
    fh = loc.groupby(["country_orig", "hs4", "firm"])["year"].min().rename("yh").reset_index()
    fp["hs4"] = fp["hs"].str[:4]
    f = fp.merge(fh, on=["country_orig", "hs4", "firm"])
    f = f[(f["yp"] == f["yh"]) & (f["yp"] >= 2013)]
    return f.groupby(["country_orig", "hs", "yp"]).size().rename("NEWL_h").reset_index().rename(columns={"yp": "year"})


def newl_inc(a: pd.DataFrame) -> pd.DataFrame:
    """B: new local exporters of the odp cell, with (inc) or without (newp) earlier exports of p from o elsewhere."""
    loc = a[~a["mne"]]
    fd = loc.groupby(["country_orig", "dest", "hs", "firm"])["year"].min().rename("yd").reset_index()
    fp = loc.groupby(["country_orig", "hs", "firm"])["year"].min().rename("yp").reset_index()
    f = fd.merge(fp, on=["country_orig", "hs", "firm"])
    f = f[f["yd"] >= 2013]
    f["inc"] = (f["yp"] < f["yd"]).astype(int)
    g = f.groupby(["country_orig", "dest", "hs", "yd"]).agg(NEWL_inc=("inc", "sum"), n=("inc", "size")).reset_index()
    g["NEWL_newp"] = g["n"] - g["NEWL_inc"]
    return g.drop(columns="n").rename(columns={"yd": "year"})


def dest_groups(s: pd.DataFrame, a: pd.DataFrame, cB: pd.DataFrame) -> pd.DataFrame:
    """B, treated cells (t0 2014-2018): the destination group of the entrant MNE (Part A, destination regressors)."""
    tr = cB[cB["t0"].between(2014, 2018)].reset_index()[["cell", "country_orig", "dest", "hs", "t0"]]
    m = a[a["mne"]][["country_orig", "dest", "hs", "year", "grp", "iso3_parent"]]
    e = m.merge(tr, on=["country_orig", "dest", "hs"])
    e = e[e["year"] == e["t0"]]
    home = e.assign(h=(e["iso3_parent"].fillna("") == e["dest"]).astype(int)).groupby("cell")["h"].max()
    # group exports to destination d from another of the nine origins before g (all chapters)
    sg = s[s["ot"] != "local"][["country_orig", "dest", "grp", "year"]].drop_duplicates()
    first = sg.groupby(["grp", "dest", "country_orig"])["year"].min().rename("y1").reset_index()
    eg = e[["cell", "grp", "dest", "country_orig", "t0"]].drop_duplicates().merge(
        first.rename(columns={"country_orig": "o2"}), on=["grp", "dest"], how="left")
    eg["served"] = ((eg["o2"] != eg["country_orig"]) & (eg["y1"] < eg["t0"])).astype(int)
    served = eg.groupby("cell")["served"].max()
    tr["Dhome"] = tr["cell"].map(home).fillna(0).astype(int)
    tr["Dgrp"] = tr["cell"].map(served).fillna(0).astype(int)
    tr["dgroup"] = np.select([tr["Dhome"] == 1, tr["Dgrp"] == 1], ["(i) parent country", "(ii) served by the group"], "(iii) rest")
    return tr.set_index("cell")[["Dhome", "Dgrp", "dgroup"]]


def ring(pA: pd.DataFrame, cA: pd.DataFrame) -> pd.DataFrame:
    """A: NL and NEWL summed over the other HS6 of the same heading and origin, by cell and year."""
    p = pA[["cell", "country_orig", "hs", "year", "NL", "NEWL"]].copy()
    p["hs4"] = p["hs"].str[:4]
    tot = p.groupby(["country_orig", "hs4", "year"])[["NL", "NEWL"]].sum(min_count=1).rename(columns={"NL": "tNL", "NEWL": "tNEWL"})
    p = p.merge(tot, left_on=["country_orig", "hs4", "year"], right_index=True, how="left")
    p["ring_NL"] = p["tNL"] - p["NL"]
    p["ring_NEWL"] = p["tNEWL"] - p["NEWL"]
    p["ring_lnNL"] = np.where(p["ring_NL"] > 0, np.log(p["ring_NL"].where(p["ring_NL"] > 0)), np.nan)
    tre = cA[cA["t0"].between(2014, 2018)].reset_index()[["cell", "country_orig", "hs"]]
    tre["hs4"] = tre["hs"].str[:4]
    ntr = tre.groupby(["country_orig", "hs4"]).size().rename("ntr_head")
    p = p.merge(ntr, left_on=["country_orig", "hs4"], right_index=True, how="left")
    p["ring_single"] = (p["ntr_head"].fillna(0) <= 1).astype(int)
    return p[["cell", "year", "ring_NL", "ring_NEWL", "ring_lnNL", "ring_single"]]


def decomposition(flags: pd.DataFrame) -> pd.DataFrame:
    f = flags.dropna(subset=["cell"]).copy()
    f["NEWL_denovo"] = (f["prov"] == "NEWL_denovo").astype(int)
    f["NEWL_div_hs4"] = (f["prov"] == "NEWL_div_hs4").astype(int)
    f["NEWL_div_other"] = (f["prov"] == "NEWL_div_other").astype(int)
    f["NEWL_div"] = f["NEWL_div_hs4"] + f["NEWL_div_other"]
    f["NEWL_persist"] = (f["persist"] == 1).astype(int)
    f["NEWL_oneoff"] = (f["persist"] == 0).astype(int)
    f["NEWL_samedest"] = (f["samedest"] == 1).astype(int)
    f["NEWL_otherdest"] = (f["samedest"] == 0).astype(int)
    cols = ["NEWL_denovo", "NEWL_div", "NEWL_div_hs4", "NEWL_div_other", "NEWL_persist", "NEWL_oneoff", "NEWL_samedest", "NEWL_otherdest"]
    g = f.groupby(["cell", "year"])[cols].sum().reset_index()
    g["cell"] = g["cell"].astype(int)
    return g


def alt_stacks(p: pd.DataFrame, keep: list[str], kind: str) -> pd.DataFrame:
    N = wide(p, "N")
    out = []
    years = list(N.columns)
    if kind == "second":
        ev = {}
        for g in COH:
            hit = (N[g - 2] == 1) & (N[g - 1] == 1) & (N[g] >= 2)
            for c in N.index[hit]:
                ev.setdefault(c, g)
        for g in COH:
            yrs = [y for y in years if max(2012, g - 4) <= y <= min(2018, g + 4)]
            tr = [c for c, gg in ev.items() if gg == g]
            ctl = N.index[(N[yrs] == 1).all(axis=1)]
            ctl = ctl.difference(tr)
            s = p[p["cell"].isin(np.r_[tr, ctl]) & p["year"].isin(yrs)][keep].copy()
            s["stack"], s["treat"] = g, s["cell"].isin(tr).astype(int)
            out.append(s)
    else:
        ev = {}
        for g in [2014, 2015, 2016, 2017]:
            hit = (N[g - 2] >= 1) & (N[g - 1] >= 1) & (N[g] == 0) & (N[g + 1] == 0)
            for c in N.index[hit]:
                ev.setdefault(c, g)
        for g in [2014, 2015, 2016, 2017]:
            yrs = [y for y in years if max(2012, g - 4) <= y <= min(2018, g + 4)]
            tr = [c for c, gg in ev.items() if gg == g]
            ctl = N.index[(N[yrs] >= 1).all(axis=1)].difference(tr)
            s = p[p["cell"].isin(np.r_[tr, ctl]) & p["year"].isin(yrs)][keep].copy()
            s["stack"], s["treat"] = g, s["cell"].isin(tr).astype(int)
            out.append(s)
    s = pd.concat(out, ignore_index=True)
    s["k"] = s["year"] - s["stack"]
    s["inR"] = 1
    return s


def main() -> None:
    V7.mkdir(parents=True, exist_ok=True)
    (V7 / "r0").mkdir(exist_ok=True)
    s, a = E6.rows()
    cls = pd.read_parquet(V6 / "classes_v6.parquet")
    cls["FIELD"] = (cls["type"] == "Field crops").astype(int)
    cuts = cls[["hs"] + [c for c in CUTS if c in cls] + ["FIELD", "PCI4A_z", "PCI6_z"]].copy()
    pA = pd.read_parquet(V6 / "ev6_A_panel.parquet")
    pB = pd.read_parquet(V6 / "ev6_B_panel.parquet")
    cA = pd.read_parquet(V6 / "ev6_cells_A.parquet")
    cB = pd.read_parquet(V6 / "ev6_cells_B.parquet")
    flags = pd.read_parquet(V6 / "ev6_A_newfirms.parquet")
    U = {}
    # ------------------------------------------------------------------ A
    pA = pA.drop(columns=[c for c in cuts.columns if c != "hs" and c in pA]).merge(cuts, on="hs", how="left")
    pA = pA.merge(newl_h(a), on=["country_orig", "hs", "year"], how="left")
    pA["NEWL_h"] = np.where(pA["year"] >= 2013, pA["NEWL_h"].fillna(0), np.nan)
    pA = pA.merge(ring(pA, cA), on=["cell", "year"], how="left")
    pA = pA.merge(decomposition(flags), on=["cell", "year"], how="left")
    dc = [c for c in pA.columns if c.startswith("NEWL_") and c not in ("NEWL_fw", "NEWL_clean", "NEWL_h")]
    for c in dc:
        pA[c] = np.where(pA["year"] >= 2013, pA[c].fillna(0), np.nan)
    pA.loc[pA["year"] > 2017, ["NEWL_persist", "NEWL_oneoff"]] = np.nan
    pA["NL_ppml"] = pA["NL"]
    keepA = ["cell", "year", "country_orig", "hs", "hs4", "hs2", "X", "XL", "N", "D", "NL", "NEWL", "NEWL_fw", "EXITL", "SURVL", "anyXL",
             "lnX", "lnXL", "lnNL", "G", "NEWL_clean", "NEWL_h", "ring_NL", "ring_NEWL", "ring_lnNL", "ring_single"] + dc + \
            [c for c in CUTS + ["FIELD", "PCI4A_z", "PCI6_z"] if c in pA]
    pA["hs4"] = pA["hs"].str[:4]
    pA["hs2"] = pA["hs"].str[:2]
    XA = wide(pA, "X")
    for plc, suf in ((False, "stk"), (True, "plc")):
        st = E6.stacks(pA, cA, keepA, placebo=plc)
        st = add_rules(st, XA, plc)
        E6.to_dta(st, V7 / f"ev7_A_{suf}.dta")
        print(f"A {suf}: {len(st):,} rows; treated R {st.loc[(st.treat == 1) & (st.inR == 1), 'cell'].nunique()}, "
              f"R+ {st.loc[(st.treat == 1) & (st.inRp == 1), 'cell'].nunique()}; controls R {st.loc[(st.treat == 0) & (st.inR == 1), 'cell'].nunique()}, "
              f"R+ {st.loc[(st.treat == 0) & (st.inRp == 1), 'cell'].nunique()}")
        if not plc:
            lost = st[(st.treat == 0) & (st.k == 0)].groupby("stack").agg(controls_R=("inR", "sum"), controls_Rplus=("inRp", "sum"))
            lost["lost"] = lost["controls_R"] - lost["controls_Rplus"]
            U["Rplus_lost_A"] = lost.reset_index()
    for kind in ("second", "last"):
        st = alt_stacks(pA, keepA, kind)
        E6.to_dta(st, V7 / f"ev7_A_{'sec' if kind == 'second' else 'last'}.dta")
        U[f"alt_{kind}"] = st[st.k == 0].groupby(["stack", "treat"])["cell"].nunique().unstack(fill_value=0).reset_index()
        print(f"A {kind}: treated events {st.loc[st.treat == 1, 'cell'].nunique()}, controls {st.loc[st.treat == 0, 'cell'].nunique()}")
    # R0 panel for the standard estimators (type a): v5 panel with g_r0
    p5 = pd.read_stata(V5 / "ev5_A.dta")
    stat = cA.reset_index()[["country_orig", "hs", "t0", "status"]]
    p5 = p5.drop(columns=[c for c in ("t0",) if c in p5]).merge(stat, on=["country_orig", "hs"], how="left")
    p5["g_r0"] = np.where(p5["status"] == "Never treated", 0.0, np.where(p5["t0"].between(2014, 2018), p5["t0"], np.nan))
    p5 = p5.drop(columns=["status"])
    E6.to_dta(p5, V7 / "r0" / "ev5_A.dta")
    print("R0 panel:", p5.drop_duplicates("cell")["g_r0"].value_counts(dropna=False).sort_index().to_dict())
    # ------------------------------------------------------------------ B
    pB = pB.drop(columns=[c for c in cuts.columns if c != "hs" and c in pB]).merge(cuts, on="hs", how="left")
    pB = pB.merge(newl_inc(a), on=["country_orig", "dest", "hs", "year"], how="left")
    for c in ("NEWL_inc", "NEWL_newp"):
        pB[c] = np.where(pB["year"] >= 2013, pB[c].fillna(0), np.nan)
    pB["NL_ppml"] = pB["NL"]
    inc = pd.read_stata(W.RAW / "WB_Income_group.dta")
    hi = set(inc.loc[inc["income_group"] == "High income", "iso3"])
    pB["hi_d"] = pB["dest"].isin(hi).astype(int)
    pB["lac_d"] = pB["dest"].isin(W.LAC_CODES).astype(int)
    dg = dest_groups(s, a, cB)
    pB["hs4"] = pB["hs"].str[:4]
    pB["hs2"] = pB["hs"].str[:2]
    keepB = ["cell", "year", "country_orig", "dest", "hs", "hs4", "hs2", "X", "XL", "N", "D", "NL", "NEWL", "NEWL_inc", "NEWL_newp", "NEWL_fw",
             "EXITL", "SURVL", "anyXL", "lnX", "lnXL", "lnNL", "G", "Dotros", "hi_d", "lac_d"] + [c for c in CUTS + ["FIELD", "PCI4A_z"] if c in pB]
    XB = wide(pB, "X")
    for plc, suf in ((False, "stk"), (True, "plc")):
        st = E6.stacks(pB, cB, keepB, placebo=plc)
        st = add_rules(st, XB, plc)
        st = st.merge(cB[["etype", "ctype"]], left_on="cell", right_index=True, how="left")
        st = st.merge(dg, left_on="cell", right_index=True, how="left")
        st["dgroup"] = np.where(st["treat"] == 1, st["dgroup"].fillna("(iii) rest"), "")
        st["op"] = pd.factorize(st["country_orig"] + "_" + st["hs"])[0] + 1
        st["od"] = pd.factorize(st["country_orig"] + "_" + st["dest"])[0] + 1
        E6.to_dta(st, V7 / f"ev7_B_{suf}.dta")
        t2 = (st.treat == 1) & (st.etype == 2)
        print(f"B {suf}: {len(st):,} rows; expansion treated R {st.loc[t2 & (st.inR == 1), 'cell'].nunique()}, R+ {st.loc[t2 & (st.inRp == 1), 'cell'].nunique()}; "
              f"controls R+ {st.loc[(st.treat == 0) & (st.inRp == 1), 'cell'].nunique()}")
        if not plc:
            lost = st[(st.treat == 0) & (st.k == 0)].groupby("stack").agg(controls_R=("inR", "sum"), controls_Rplus=("inRp", "sum"))
            lost["lost"] = lost["controls_R"] - lost["controls_Rplus"]
            U["Rplus_lost_B"] = lost.reset_index()
            U["dgroup_counts"] = st[t2 & (st.k == 0)].groupby(["dgroup"]).agg(cells_R=("inR", "sum"), cells_Rplus=("inRp", "sum")).reset_index()
            # support of EV6c and EV6h: treated cells with a control in the same destination x chapter (x heading) x year x stack
            ok = st[(st.inRp == 1) & (st.k == 0)]
            for lab, key in (("EV6c", "hs2"), ("EV6h", "hs4"), ("EV6", None)):
                kk = ["stack", "dest", key] if key else ["stack", "country_orig", "hs"]
                cc = ok[ok.treat == 0].groupby(kk).size().rename("nc")
                tt = ok[(ok.treat == 1) & (ok.etype == 2)].merge(cc, left_on=kk, right_index=True, how="left")
                U.setdefault("support_B", []).append({"FE": lab, "Treated expansion cells with R+(g)": tt["cell"].nunique(),
                                                      "with a control in the same group": tt.loc[tt["nc"].fillna(0) > 0, "cell"].nunique()})
    U["support_B"] = pd.DataFrame(U["support_B"])
    # ------------------------------------------------------------------ universe additions (V7-00 C, V7-01 points 7 and 8, V7-04)
    tot = a["value_fob"].sum()
    b2 = []
    lv = {"origin x chapter": ["country_orig", "hs2"], "origin x type of production": ["country_orig", "type"],
          "origin-destination pair": ["country_orig", "dest"]}
    aa = a.merge(cls[["hs", "type"]], on="hs", how="left")
    aa["hs2"] = aa["hs"].str[:2]
    for lab, k in lv.items():
        g = aa.groupby(k).agg(X=("value_fob", "sum")).reset_index()
        nm = aa[aa["mne"]].groupby(k)["year"].min().rename("t0")
        g = g.merge(nm, left_on=k, right_index=True, how="left")
        st_ = np.select([g["t0"].isna(), g["t0"] <= 2013], ["Never treated", "MNE in 2012 or 2013"], g["t0"].fillna(0).astype(int).astype(str))
        for s_, y in g.groupby(st_):
            b2.append({"Level": lab, "Status": s_, "Cells": len(y), "Share of agricultural exports (%)": 100 * y["X"].sum() / tot})
    U["block2_levels"] = pd.DataFrame(b2)
    chg = set(cls.loc[cls["hs_chg"] == 1, "hs"])
    b4 = []
    for lev, c in (("A", cA), ("B", cB)):
        for g in COH:
            y = c[(c["status"] == str(g)) & (c[f"R_{g}"] == 1)]
            b4.append({"Level": lev, "Cohort": g, "First entries with R(g)": len(y), "of which in hs_chg codes": int(y["hs"].isin(chg).sum())})
    U["block4_hs_chg"] = pd.DataFrame(b4)
    k0 = pA[(pA["t0"].between(2014, 2018)) & (pA["year"] == pA["t0"])].merge(cA[[f"R_{g}" for g in COH]], left_on="cell", right_index=True)
    k0 = k0[[r[f"R_{int(t)}"] == 1 for t, r in zip(k0["t0"], k0.to_dict("records"))]]
    U["block4_newl_k0"] = k0.assign(chg=k0["hs"].isin(chg)).groupby("t0").apply(
        lambda y: pd.Series({"NEWL at k = 0, treated cells with R(g)": y["NEWL"].sum(), "of which in hs_chg codes": y.loc[y["chg"], "NEWL"].sum()})
    ).reset_index().rename(columns={"t0": "Cohort"})
    # thresholds
    th = pd.read_parquet(V6 / "ev6_cells_H.parquet")
    nh = int(sum(th.loc[th["status"] == str(g), f"R_{g}"].sum() for g in COH))
    U["thresholds"] = pd.DataFrame([
        {"Count": "Treated headings with R(g) (N4)", "Value": nh, "Threshold": 150, "Estimated": "yes" if nh >= 150 else "no"},
        {"Count": "Second MNE events, product cells", "Value": int(U["alt_second"].get(1, pd.Series(dtype=int)).sum()), "Threshold": 300},
        {"Count": "Last MNE leaves events, product cells", "Value": int(U["alt_last"].get(1, pd.Series(dtype=int)).sum()), "Threshold": 300}])
    U["thresholds"]["Estimated"] = np.where(U["thresholds"]["Value"] >= U["thresholds"]["Threshold"], "yes", "no")
    # V7-04 (b) and (c)
    V = cls["v_1218"].sum()
    U["hs_chg_products"] = pd.DataFrame([{"Products with hs_chg = 1": int(cls["hs_chg"].sum()), "of": len(cls),
                                          "Share of exports 2012-2018 (%)": 100 * cls.loc[cls["hs_chg"] == 1, "v_1218"].sum() / V}])
    rows = []
    for lev, fn in (("A", "ev7_A_stk.dta"), ("B", "ev7_B_stk.dta")):
        st = pd.read_stata(V7 / fn, columns=["cell", "stack", "treat", "inR", "hs_chg", "k"])
        z = st[(st.k == 0) & (st.inR == 1)]
        for (g, t), y in z.groupby(["stack", "treat"]):
            rows.append({"Level": lev, "Stack": g, "Group": "treated" if t == 1 else "comparison", "Cells with R(g)": y["cell"].nunique(),
                         "with hs_chg = 1": y.loc[y["hs_chg"] == 1, "cell"].nunique()})
    U["hs_chg_cells"] = pd.DataFrame(rows)
    fe_ = pA[pA["t0"].between(2013, 2018) & (pA["year"] == pA["t0"])].assign(chg=lambda x: x["hs"].isin(chg))
    U["hs_chg_first_entries"] = fe_.groupby(["year", "country_orig", "chg"]).size().unstack(fill_value=0).reset_index().rename(
        columns={False: "First entries, hs_chg = 0", True: "First entries, hs_chg = 1"})
    nl = pA[pA["year"] >= 2013].assign(chg=lambda x: x["hs"].isin(chg)).groupby(["year", "country_orig", "chg"])["NEWL"].sum().unstack(fill_value=0)
    U["hs_chg_newl"] = nl.reset_index().rename(columns={False: "New local exporters, hs_chg = 0", True: "New local exporters, hs_chg = 1"})
    # ------------------------------------------------------------------ V7-09 F: who the new exporters of the treated destination cells are
    loc = a[~a["mne"]]
    fd = loc.groupby(["country_orig", "dest", "hs", "firm"])["year"].min().rename("year").reset_index()
    fp = loc.groupby(["country_orig", "hs", "firm"])["year"].min().rename("yp").reset_index()
    f = fd[fd["year"] >= 2013].merge(fp, on=["country_orig", "hs", "firm"])
    f["prov"] = np.where(f["yp"] < f["year"], "NEWL_inc", "NEWL_newp")
    nxt = loc[["country_orig", "dest", "hs", "firm", "year"]].drop_duplicates()
    f = f.merge(nxt.assign(year=nxt["year"] - 1, persist=1), on=["country_orig", "dest", "hs", "firm", "year"], how="left")
    f["persist"] = np.where(f["year"] <= 2017, f["persist"].fillna(0), np.nan)
    v = loc.groupby(["country_orig", "dest", "hs", "firm", "year"])["value_fob"].sum().rename("v").reset_index()
    f = f.merge(v, on=["country_orig", "dest", "hs", "firm", "year"], how="left")
    med = v.groupby(["country_orig", "dest", "hs", "year"])["v"].median().rename("med")
    f = f.merge(med, left_on=["country_orig", "dest", "hs", "year"], right_index=True, how="left")
    f["relsize"] = f["v"] / f["med"]
    ids = pB.drop_duplicates("cell")[["cell", "country_orig", "dest", "hs"]]
    f = f.merge(ids, on=["country_orig", "dest", "hs"], how="left")
    f.to_parquet(V7 / "ev7_B_newfirms.parquet", index=False)
    pickle.dump(U, open(V7 / "ev7_universe.pkl", "wb"))
    for k_, v_ in U.items():
        print(f"--- {k_}")
        print(v_.head(12).to_string(index=False) if isinstance(v_, pd.DataFrame) else v_)


if __name__ == "__main__":
    main()
