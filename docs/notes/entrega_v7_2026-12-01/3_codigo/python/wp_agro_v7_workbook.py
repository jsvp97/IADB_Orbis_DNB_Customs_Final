"""
wp_agro_v7_workbook.py  --  docs/notes/WP_paperagro_v7_master_estimates.xlsx and docs/notes/figures_v7/ (round v7)
===================================================================================================================

    WP_HS07=1 WP_YEARS=2012-2018 WP_SCOPES=agro python wp_agro_v7_workbook.py [--no-figures]

The v7 workbook is the v6 workbook rebuilt on the HS 2007 base (every inherited sheet re-run with the same code on the exports
in HS 2007, with the corrections of V7-01) plus the sheets of round v7 (especificaciones_estimaciones_v7_2026-11-30): 10.4,
13.1 to 13.12, 14.1 to 14.4, 15.1 to 15.6, 16.1 and 16.2; a Decision set table at the top of Main results (K1 to K4, S1 to S5),
above the Primary set of v6 estimated on the HS 2007 base; the column Block in All estimates; and the figures v7_fig1 to v7_fig7,
the 43 variant figures of V7-11 (figures_v7/variants) and one figure for every other event-study estimation of the workbook
(figures_v7/all_event_studies, drawn from the event-study rows). The inherited v5 figures go to figures_v7/inherited_v5 and
the v6 ones to figures_v7/inherited_v6. The v6 workbook (HS 2017) is not touched.
"""
from __future__ import annotations

import os
import pickle
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

os.environ["WP_HS07"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wp_common as W  # noqa: E402
import wp_agro_v5_workbook as B  # noqa: E402
import wp_agro_v6_workbook as V6W  # noqa: E402
import wp_agro_v6_answers as ANS  # noqa: E402

assert W.HS07
ROOT = W.ROOT
OUT7 = W.WP_OUT / "agro" / "v7"
OUT6 = W.WP_OUT / "agro" / "v6"
V6, V7 = W.WP_INT / "v6", W.WP_INT / "v7"
NOTES = ROOT / "docs" / "notes"
FIG7 = NOTES / "figures_v7"
XLSX7 = NOTES / "WP_paperagro_v7_master_estimates.xlsx"
HS17_OUT6 = ROOT / "output" / "wp_2012_2018" / "agro" / "v6"
HS17_V6 = ROOT / "data" / "intermediate" / "wp" / "v6"
st = B.stars
name = V6W.name
OUTN = V6W.OUTN
OUTN.update({"NEWL_h": ("New local exporters, new to the heading", "Change in new local exporters"),
             "NEWL_inc": ("New local exporters that already exported the product elsewhere", "Change in new local exporters"),
             "NEWL_newp": ("New local exporters new to the product", "Change in new local exporters"),
             "ring_NL": ("Local exporters of the other HS6 of the heading", "Change in local exporters"),
             "ring_NEWL": ("New local exporters of the other HS6 of the heading", "Change in new local exporters"),
             "ring_lnNL": ("ln local exporters of the other HS6 of the heading", "Change in log points"),
             "NL_ppml": ("Number of local exporters (PPML)", "Change in log points"),
             "NEWL_denovo": ("New local exporters that exported nothing from the origin", "Change"),
             "NEWL_div": ("New local exporters that exported other products", "Change"),
             "NEWL_div_hs4": ("... another HS6 of the same heading", "Change"), "NEWL_div_other": ("... products of other headings", "Change"),
             "NEWL_persist": ("New local exporters that export again in t + 1", "Change"), "NEWL_oneoff": ("New local exporters that do not export in t + 1", "Change"),
             "NEWL_samedest": ("New local exporters to a destination already served by an MNE", "Change"),
             "NEWL_otherdest": ("New local exporters to other destinations", "Change")})
TERMS = V6W.TERMS
TLAB = V6W.TLAB
EVFE_A = {"EV2": "EV2: cell + origin x year (by stack)", "EV3": "EV3: EV2 + type of production x year", "EV4": "EV4: EV2 + HS chapter x year",
          "EV8": "EV8: EV2 + HS4 heading x year", "EV9": "EV9: EV2 + HS6 product x year"}
EVFE_B = {"EV3": "EV3: cell + origin x destination x year (by stack)", "EV6": "EV6: EV3 + origin x product x year",
          "EV6c": "EV6c: EV6 + destination x HS chapter x year", "EV6h": "EV6h: EV6 + destination x HS4 heading x year",
          "EV7": "EV7: EV6 + destination x product x year", "FE4=EV3": "FE4 = EV3"}
LEV = {"A": "N1, product cells", "B": "N6, destination cells", "H": "N4, heading cells"}


def evfe(level, fe):
    return (EVFE_A if level == "A" else EVFE_B).get(fe, fe)


# ---------------------------------------------------------------------------------------------------------------------
# loaders
# ---------------------------------------------------------------------------------------------------------------------
def ev7(level, block):
    f = OUT7 / f"ev7_{level}_{block}.dta"
    if not f.exists():
        return pd.DataFrame()
    try:
        d = pd.read_stata(f)
    except Exception:  # noqa: BLE001
        return pd.DataFrame()
    for c in ("b", "se", "p"):
        d[c] = d[c].astype(float).round(6)
    d["level"] = level
    return d


TRENDS = {"none": "no trend (main specification)", "lt": "cell linear trend over the full window",
          "pt": "cell linear trend estimated before entry, extrapolated"}
TBLOCKS = {"A": ("rpmain", "rpchk", "rpcohort", "newlh", "het7", "hetplc7", "ring", "decomp", "second", "last", "rpplc"),
           "B": ("dmain", "dfe", "dgrp", "dE", "rpplc", "rpcohort", "het7", "hetplc7", "var")}
PTBLOCKS = {"A": ("rpmain", "rpcohort", "rpplc"), "B": ("dmain", "dfe", "rpplc")}


def ev7t(level, block, trend):
    """Event study of v7 re-estimated with a cell x stack linear trend (2026-12-01): trend lt or pt."""
    d = ev7(level, f"{block}_{trend}")
    if len(d):
        d["trend"] = trend
    return d


def tlab(d, trend):
    """Copy with the trend named in the variant (for sheets, long rows and figures)."""
    if not len(d):
        return d
    return d.assign(variant=d["variant"] + " | " + TRENDS[trend])


def trend_summary(E):
    """Key rows of the decision set and the v6 primary set without trend, with the full-window trend (lt) and with the pre-entry trend (pt)."""
    T = E["T"]
    src = {"none": {"A_rpmain": E["A_rpmain"], "A_rpplc": E["A_rpplc"], "B_dmain": E["B_dmain"], "B_dfe": E["B_dfe"], "B_rpplc": E["B_rpplc"],
                    "v6": E["v6_A_main"]}}
    for t in ("lt", "pt"):
        src[t] = {k: T.get((k[0], k[2:], t), pd.DataFrame()) for k in ("A_rpmain", "A_rpplc", "B_dmain", "B_dfe", "B_rpplc")}
        src[t]["v6"] = T.get(("A", "rpmain", t), pd.DataFrame())
    defs = [("K2: NEWL, R+(g), years 0 to 2", "A_rpmain", "NEWL", "Avg02", {"variant": "main", "est": "ols", "rule": "R+(g)"}),
            ("K3: anyXL, R+(g), years 1 and 2", "A_rpmain", "anyXL", "Avg12", {"variant": "main", "est": "ols", "rule": "R+(g)"}),
            ("T5: NEWL, R(g), years 0 to 2", "v6", "NEWL", "Avg02", {"variant": "main", "est": "ols"}),
            ("T6: anyXL, R(g), years 0 to 2", "v6", "anyXL", "Avg02", {"variant": "main", "est": "ols"}),
            ("ln XL, R+(g)", "A_rpmain", "lnXL", "Avg02", {"variant": "main", "est": "ols", "rule": "R+(g)"}),
            ("ln X, R+(g)", "A_rpmain", "lnX", "Avg02", {"variant": "main", "est": "ols", "rule": "R+(g)"}),
            ("NL, R+(g)", "A_rpmain", "NL", "Avg02", {"variant": "main", "est": "ols", "rule": "R+(g)"}),
            ("Placebo of K2 (g - 3)", "A_rpplc", "NEWL", "Avg02", {"est": "ols"}),
            ("Placebo of K3 (g - 3)", "A_rpplc", "anyXL", "Avg12", {"est": "ols"}),
            ("K4: NEWL, destination cells, EV6c", "B_dfe", "NEWL", "Avg02", {"variant": "main", "fe": "EV6c"}),
            ("S2: NEWL, destination cells, EV6h", "B_dfe", "NEWL", "Avg02", {"variant": "main", "fe": "EV6h"}),
            ("NEWL, destination cells, EV6", "B_dmain", "NEWL", "Avg02", {"variant": "main", "est": "ols"}),
            ("ln NL, destination cells, EV6", "B_dmain", "lnNL", "Avg02", {"variant": "main", "est": "ols"}),
            ("ln X, destination cells, EV6", "B_dmain", "lnX", "Avg02", {"variant": "main", "est": "ols"}),
            ("Placebo of K4 (g - 3), EV6c", "B_rpplc", "NEWL", "Avg02", {"fe": "EV6c"})]
    out = []
    for lab, k, y, term, flt in defs:
        row = {"Row": lab}
        for t in ("none", "lt", "pt"):
            d = src[t].get(k, pd.DataFrame())
            f = dict(flt)
            if k == "v6" and t != "none":
                f["rule"] = "R(g)"
            r = summary_table(d, [(lab, d, y, term, f)]).iloc[0] if len(d) else None
            tag = {"none": "no trend", "lt": "full-window trend", "pt": "pre-entry trend"}[t]
            if r is None or pd.isna(r.get("Average")):
                row[f"{tag}: estimate"] = ""
                continue
            row[f"{tag}: estimate"] = round(r["Average"], 4)
            row[f"{tag}: SE"] = round(r["SE"], 4)
            row[f"{tag}: p"] = round(r["p"], 4)
            row[f"{tag}: pre-trend p"] = None if pd.isna(r.get("Pre-trend p")) else round(r["Pre-trend p"], 3)
        out.append(row)
    return pd.DataFrame(out)


def regs7(step):
    f = OUT7 / f"v7_regs_{step}.pkl"
    return pickle.load(open(f, "rb")) if f.exists() else []


def desc7(step):
    f = OUT7 / f"v7_desc_{step}.pkl"
    return pickle.load(open(f, "rb")) if f.exists() else {}


def avg(d, outcome, term="Avg02", **flt):
    x = d[(d["outcome"] == outcome) & (d["term"] == term)] if len(d) else d
    for k, v in flt.items():
        x = x[x[k] == v]
    return x.iloc[0] if len(x) else None


def ci(r):
    return f"[{r['b'] - 1.96 * r['se']:.3f}, {r['b'] + 1.96 * r['se']:.3f}]" if r is not None and np.isfinite(r["b"]) else ""


def honest7(prefix="honest_v7_"):
    rows = []
    for f in sorted(OUT7.glob(f"{prefix}*.txt")):
        t = f.read_text(errors="ignore")
        m = re.match(r"honest_v7_(\w)_(\w+?)_(\w+)\.txt", f.name)
        if not m:
            continue
        lev, tag, y = m.groups()
        for kind in ("RM", "SD"):
            blk = t.split(f"HONEST {kind}")[1] if f"HONEST {kind}" in t else ""
            blk = blk.split("HONEST")[0]
            tab = re.findall(r"\|\s*([\d.]+|\.)\s*\|\s*(-?[\d.]+)\s*\|\s*(-?[\d.]+)\s*\|", blk)
            orig = [r for r in tab if r[0] == "."]
            grid = [(float(a), float(b), float(c)) for a, b, c in tab if a != "."]
            brk = next((M for M, lb, ub in grid if lb <= 0 <= ub), np.nan)
            rows.append({"Level": lev, "Sample": tag, "Outcome": name(y), "Average": "k = 1 and 2" if y == "anyXL" else "k = 0 to 2",
                         "Restriction": "relative magnitudes (Mbar)" if kind == "RM" else "linear trend, smoothness (M)",
                         "95 percent interval, no violation": f"[{orig[0][1]}, {orig[0][2]}]" if orig else "",
                         "Breakdown value (smallest M at which the interval includes 0)": brk,
                         "Interval at each M": "; ".join(f"{M:g}: [{lb:.3f}, {ub:.3f}]" for M, lb, ub in grid[:12])})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------------
# rendering of v7 event-study results (the v6 renderer with the rule, Avg12 and zero-by-construction rows)
# ---------------------------------------------------------------------------------------------------------------------
def render_ev7(d, title, info, outs=None, base=None, v6ref=None, level="A"):
    rows = [[title]] + [[x] for x in info]
    if not len(d):
        rows.append(["Not estimated (no results file)."])
        return rows
    for (rule, var, grp, fe, cl), x in d.groupby(["rule", "variant", "group", "fe", "clus"], sort=False):
        ys = [y for y in (outs or list(dict.fromkeys(x["outcome"]))) if y in set(x["outcome"])]
        if not ys:
            continue
        cols = sorted(dict.fromkeys((y, e) for y, e in zip(x["outcome"], x["est"]) if y in ys), key=lambda c: ys.index(c[0]))
        rows.append([])
        rows.append([f"Rule: {rule}. Variant: {var}. Group: {grp}. Fixed effects: {evfe(level, fe)}. Cluster: {cl}."])
        rows.append(["Outcome"] + [name(y) for y, e in cols])
        rows.append(["Estimator"] + [{"ols": "OLS, aligned stacks", "ppml": "PPML, aligned stacks"}.get(e, e) for y, e in cols])

        def get(y, e, term):
            r = x[(x["outcome"] == y) & (x["est"] == e) & (x["term"] == term)]
            return r.iloc[0] if len(r) else None
        for t in TERMS:
            b, s = [], []
            for y, e in cols:
                if t == "Tm1":
                    b.append("0 (base)"); s.append(""); continue
                if get(y, e, f"{t}_zero") is not None:
                    b.append("0 by construction"); s.append(""); continue
                r = get(y, e, t)
                u, v = V6W.fmt(r["b"], r["se"], r["p"]) if r is not None else ("", "")
                b.append(u); s.append(v)
            rows += [[TLAB[t]] + b, [""] + s]
        for t, lab in (("Avg02", "Average effect, years 0 to 2 (main; anyXL under R+(g): see years 1 and 2)"), ("Avg12", "Average effect, years 1 and 2"),
                       ("Avg04", "Average effect, years 0 to 4")):
            b, s, c = [], [], []
            for y, e in cols:
                r = get(y, e, t)
                u, v = V6W.fmt(r["b"], r["se"], r["p"]) if r is not None else ("", "")
                b.append(u); s.append(v); c.append(ci(r))
            rows += [[lab] + b, [""] + s]
            if t in ("Avg02", "Avg12"):
                rows.append([f"95 percent interval ({lab.split(',')[0].lower()})"] + c)
        rows.append(["p value, no difference before entry (b-3 = b-2 = 0; anyXL: b-3 = 0)"] +
                    [f"{get(y, e, 'pre_test')['p']:.3f}" if get(y, e, "pre_test") is not None else "" for y, e in cols])
        rows.append(["Mean of the outcome in g - 1, entered cells"] + [f"{get(y, e, 'mean_gm1_treated')['b']:.3f}" if get(y, e, "mean_gm1_treated") is not None else "" for y, e in cols])
        rows.append(["Mean of the outcome in g - 1, comparison cells"] + [f"{get(y, e, 'mean_gm1_controls')['b']:.3f}" if get(y, e, "mean_gm1_controls") is not None else "" for y, e in cols])
        rows.append(["Effect (average 0 to 2) as a percentage of the treated mean in g - 1"] + [
            (lambda r, m: f"{100 * r['b'] / m['b']:.1f}" if r is not None and m is not None and m["b"] else "")(get(y, e, "Avg02"), get(y, e, "mean_gm1_treated")) for y, e in cols])
        if v6ref is not None:
            rows.append(["v6 number: the same design with R(g), HS 2007 base (sheet 12.1 or 12.3)"] + [V6W.fmt(*v6ref[y])[0] if y in v6ref else "" for y, e in cols])
        rows.append(["Observations"] + [f"{int(get(y, e, 'cells')['N']):,}" if get(y, e, "cells") is not None else "" for y, e in cols])
        rows.append(["Entered cells"] + [f"{int(get(y, e, 'cells')['ntreat']):,}" if get(y, e, "cells") is not None else "" for y, e in cols])
        rows.append(["Comparison cells"] + [f"{int(get(y, e, 'cells')['nclus']):,}" if get(y, e, "cells") is not None and np.isfinite(get(y, e, "cells")["nclus"]) else "" for y, e in cols])
        cl_rows = sorted({t for t in x["term"] if t.startswith("clusters_")})
        for t in cl_rows:
            rows.append([f"Clusters ({t[9:]})"] + [f"{int(get(y, e, t)['ntreat']):,}" if get(y, e, t) is not None else "" for y, e in cols])
        for t in ("Tm3", "Tm2", "Tp0", "Tp1", "Tp2"):
            rows.append([f"Entered cells / clusters identifying: {TLAB[t]}"] + [
                (lambda r: f"{int(r['ntreat'])} / " + (f"{int(r['nclus'])}" if np.isfinite(r["nclus"]) else "") if r is not None and np.isfinite(r["ntreat"]) else "")(get(y, e, t)) for y, e in cols])
        bad = x[x["status"] != "ok"]
        if len(bad):
            rows.append(["Not estimated"] + ["; ".join(bad.loc[bad["outcome"] == y, "status"].unique()) for y, e in cols])
    rows.append(["Standard errors in parentheses. *** p<0.01, ** p<0.05, * p<0.1. Stacks aligned by cohort; R+(g) = R(g) plus exports in g, required of "
                 "the comparison cells (the entered cells meet it by definition). Under R+(g) anyXL in k = 0 is 1 in every cell: its main average is "
                 "that of k = 1 and 2. '0 by construction': the outcome has no variance among the entered cells at that event time."])
    return rows


def ev7_longs(d, sheet, request, role_fn, level=None):
    out = []
    if not len(d):
        return out
    keep = d["term"].isin(TERMS + ["Avg02", "Avg12", "Avg04", "pre_test", "AvgW02"]) | d["term"].str.contains(r"_c20|Avg02_c|p_equal", regex=True)
    for _, r in d[keep].iterrows():
        lev = level or r.get("level", "A")
        plc = r["block"] in ("rpplc", "hetplc7")
        out.append({"Table": sheet, "Panel": f"{LEV.get(lev, lev)}; {'placebo at g - 3; ' if plc else ''}{r['variant']}; {r['group']}",
                    "Column": f"{name(r['outcome'])}, {r['est']}", "Dependent variable": name(r["outcome"]), "Regressor": TLAB.get(r["term"], r["term"]),
                    "Coefficient": r["b"], "Standard error": r["se"], "p value": r["p"], "Stars": st(r["p"]), "Observations": r["N"],
                    "Fixed effects": evfe(lev, r["fe"]), "Clustered by": r["clus"], "Sample": f"aligned stacks, {r['rule']}", "Estimator": r["est"],
                    "Column in the note": "Not shown", "Request": request, "Role": role_fn(r), "FE code": r["fe"],
                    "Cut variable": r["variant"] if r["block"] in ("het7", "hetplc7", "dgrp", "second", "last") else "", "Group": r["group"],
                    "Block": r["block"]})
    return out


def longs_regs7(recs, sheet, cut=""):
    out = V6W.longs_from_regs(recs, sheet, cut)
    sing = {(r["panel"], str(r["col"]), r["dep"]): r.get("singletons") for r in recs}
    for o in out:
        o["Singletons dropped"] = sing.get((o["Panel"], o["Column"], o["Dependent variable"]))
        o["Block"] = "regression"
    return out


def put_desc(ws, dd, labels=None):
    r0 = ws.max_row + 2
    for k, df in dd.items():
        if isinstance(df, str):
            ws.cell(row=r0, column=1, value=df)
            r0 += 2
            continue
        if isinstance(df, dict):
            for kk, dfi in df.items():
                put_desc(ws, {kk: dfi}, labels)
            r0 = ws.max_row + 2
            continue
        if not isinstance(df, pd.DataFrame):
            continue
        ws.cell(row=r0, column=1, value=(labels or {}).get(k, k))
        r0 += 1
        for j, cn in enumerate(df.columns):
            ws.cell(row=r0, column=j + 1, value=str(cn))
        for _, row in df.iterrows():
            r0 += 1
            for j, v in enumerate(row.tolist()):
                ws.cell(row=r0, column=j + 1, value=(None if isinstance(v, float) and not np.isfinite(v) else
                                                     (round(v, 4) if isinstance(v, float) else (str(v) if not isinstance(v, (int, float, str)) else v))))
        r0 += 2


def summary_table(d, rows_def):
    """One row per (label, filter, outcome, term): average, SE, p, interval, pre-trend p, cells."""
    out = []
    for lab, dd, y, term, extra in rows_def:
        if dd is None or not len(dd):
            out.append({"Row": lab, "Outcome": name(y), "Average": None, "Note": "not available"})
            continue
        x = dd[dd["outcome"] == y]
        for k, v in (extra or {}).items():
            x = x[x[k] == v]
        a = x[x["term"] == term]
        pre = x[x["term"] == "pre_test"]
        cells = x[x["term"] == "cells"]
        if not len(a):
            out.append({"Row": lab, "Outcome": name(y), "Average": None, "Note": "; ".join(x["status"].unique()) if len(x) else "not available"})
            continue
        a = a.iloc[0]
        out.append({"Row": lab, "Outcome": name(y), "Average": a["b"], "SE": a["se"], "p": a["p"], "Stars": st(a["p"]), "95 percent interval": ci(a),
                    "Average of": {"Avg02": "years 0 to 2", "Avg12": "years 1 and 2"}.get(term, term),
                    "Pre-trend p": pre["p"].iloc[0] if len(pre) else None, "Entered cells": cells["ntreat"].iloc[0] if len(cells) else None,
                    "Comparison cells": cells["nclus"].iloc[0] if len(cells) else None, "Rule": a.get("rule", "R(g)"), "FE": a["fe"], "Cluster": a["clus"]})
    return pd.DataFrame(out)


# ---------------------------------------------------------------------------------------------------------------------
# decision set (Part E)
# ---------------------------------------------------------------------------------------------------------------------
def decision_rows(E):
    rows = []
    race = regs7("race4")

    def rrow(pred):
        return next((r for r in race if pred(r)), None)
    k1 = {}
    for dep in ("lnX", "lnXL"):
        r4 = rrow(lambda r, d=dep: r["role"] == "primary" and r["dep"] == d)
        r6 = rrow(lambda r, d=dep: r["dep"] == d and r["regs"][0] == "lnN" and r["col"] == "(10) FE6" and "column (10)" in r["panel"] and "PCI6" not in r["panel"])
        if r4:
            c4 = r4["cells"].get("lnNxPCI4A_z")
            c6 = r6["cells"].get("lnNxPCI4A_z") if r6 else None
            k1[dep] = (c4, c6, r4)
    if k1:
        ok = any(c4 and c4[0] < 0 and c4[2] < 0.10 and c6 and c6[0] < 0 for c4, c6, _ in k1.values())
        txt = "; ".join(f"{d}: FE4 {c4[0]:+.3f} (SE {c4[1]:.3f}, p {c4[2]:.3f}), FE6 {c6[0]:+.3f} (p {c6[2]:.3f})" if c4 and c6 else f"{d}: not available"
                        for d, (c4, c6, _) in k1.items())
        alt = "; ".join(f"{d} p with " + ", ".join(f"{a} {r['alt'][a]['lnNxPCI4A_z'][1]:.3f}" for a in r.get("alt", {}) if "lnNxPCI4A_z" in r["alt"][a])
                        for d, (_, _, r) in k1.items())
        rows.append(("K1", "ln N x PCI4A_z in column (10) of 15.2, FE4, CL2, ln X and ln XL", "", "", "", "",
                     "negative with p < 0.10 in at least one, same sign in FE6", "yes" if ok else "no", txt + ". Cluster variants: " + alt))
    A, plc = E.get("A_rpmain", pd.DataFrame()), E.get("A_rpplc", pd.DataFrame())
    chk = E.get("A_rpchk", pd.DataFrame())
    k2 = avg(A, "NEWL", variant="main", est="ols")
    if k2 is not None:
        pre = avg(A, "NEWL", "pre_test", variant="main", est="ols")
        pl = avg(plc, "NEWL", "Avg02")
        w17 = avg(chk, "NEWL", variant="without the 2017 cohort")
        nh = avg(chk, "NEWL_h", variant="NEWL_h (new to the heading)")
        ok = (k2["b"] > 0 and k2["p"] < 0.05 and pre is not None and pre["p"] >= 0.10 and pl is not None and pl["p"] >= 0.10
              and w17 is not None and w17["b"] > 0 and nh is not None and nh["b"] > 0)
        rows.append(("K2", "NEWL, N1, R+(g), average 0 to 2, EV2, CL-op (14.1)", round(k2["b"], 4), round(k2["se"], 4), ci(k2), round(k2["p"], 4),
                     "positive, p < 0.05; pre-trend p >= 0.10; placebo not significant at 10%; same sign without 2017 and with NEWL_h", "yes" if ok else "no",
                     f"pre-trend p {pre['p']:.3f}; placebo {pl['b']:+.3f} (p {pl['p']:.3f}); without 2017 {w17['b']:+.3f} (p {w17['p']:.3f}); NEWL_h {nh['b']:+.3f} (p {nh['p']:.3f})"
                     if (pre is not None and pl is not None and w17 is not None and nh is not None) else ""))
    k3 = avg(A, "anyXL", "Avg12", variant="main", est="ols")
    if k3 is not None:
        pl = avg(plc, "anyXL", "Avg12")
        v1 = avg(A, "anyXL", "Avg12", variant="cluster HS6 product")
        v2 = avg(A, "anyXL", "Avg12", variant="cluster HS4 heading")
        ok = (k3["b"] - 1.96 * k3["se"] > -0.05) and pl is not None and pl["p"] >= 0.10
        rows.append(("K3", "anyXL, N1, R+(g), average of k = 1 and 2, EV2, CL-op (14.1)", round(k3["b"], 4), round(k3["se"], 4), ci(k3), round(k3["p"], 4),
                     "lower bound of the 95% interval above -0.05; placebo not significant at 10%", "yes" if ok else "no",
                     (f"placebo (k = 1, 2) {pl['b']:+.3f} (p {pl['p']:.3f}); " if pl is not None else "") +
                     (f"CL-hs6 SE {v1['se']:.3f}, CL-hs4 SE {v2['se']:.3f}" if v1 is not None and v2 is not None else "")))
    fe, Bp = E.get("B_dfe", pd.DataFrame()), E.get("B_rpplc", pd.DataFrame())
    k4 = avg(fe, "NEWL", variant="main", fe="EV6c", clus="CL-B")
    if k4 is not None:
        pre = avg(fe, "NEWL", "pre_test", variant="main", fe="EV6c", clus="CL-B")
        pl = avg(Bp, "NEWL", fe="EV6c")
        sup = E["U7"]["support_B"]
        ns = int(sup.loc[sup["FE"] == "EV6c", "with a control in the same group"].iloc[0]) if len(sup) else 0
        ok = k4["b"] > 0 and k4["p"] < 0.05 and pre is not None and pre["p"] >= 0.10 and pl is not None and pl["p"] >= 0.10 and ns >= 150
        rows.append(("K4", "NEWL, N6 expansion event, R+(g), average 0 to 2, EV6c, CL-B (16.1)", round(k4["b"], 4), round(k4["se"], 4), ci(k4), round(k4["p"], 4),
                     "positive, p < 0.05; pre-trend p >= 0.10; placebo not significant at 10%; >= 150 treated cells with support", "yes" if ok else "no",
                     (f"pre-trend p {pre['p']:.3f}; placebo {pl['b']:+.3f} (p {pl['p']:.3f}); " if pre is not None and pl is not None else "") + f"treated cells with support {ns}"))
    # secondaries
    rows.append(("S1", "ln N x 1[bico = Bulk] in column (13) of 15.2", "", "", "", "", "secondary", "not estimable",
                 "The USDA FAS BICO list could not be obtained (see Technical notes)."))
    s2 = avg(fe, "NEWL", variant="main", fe="EV6h", clus="CL-B")
    if s2 is not None:
        sup = E["U7"]["support_B"]
        ns = int(sup.loc[sup["FE"] == "EV6h", "with a control in the same group"].iloc[0]) if len(sup) else 0
        rows.append(("S2", "K4 with EV6h (16.1)", round(s2["b"], 4), round(s2["se"], 4), ci(s2), round(s2["p"], 4), "secondary", "", f"treated cells with support {ns}"))
    s3 = avg(chk, "NEWL", variant="EV9")
    if s3 is not None:
        rows.append(("S3", "K2 with EV9 (14.1)", round(s3["b"], 4), round(s3["se"], 4), ci(s3), round(s3["p"], 4), "secondary", "", ""))
    g = E.get("B_dgrp", pd.DataFrame())
    if len(g):
        x = g[(g["variant"] == "dgroup") & (g["outcome"] == "NEWL") & (g["fe"] == "EV6c")]
        gi = x[(x["term"] == "Avg02") & x["group"].str.startswith("(ii)")]
        giii = x[(x["term"] == "Avg02") & x["group"].str.startswith("(iii)")]
        pe = x[x["term"] == "p_equal_avg02"]
        if len(gi) and len(giii):
            # S4 is the equality between (ii) and (iii): from the two averages and their standard errors (the joint test over three groups is in 16.1)
            b2, s2_, b3, s3_ = gi.iloc[0]["b"], gi.iloc[0]["se"], giii.iloc[0]["b"], giii.iloc[0]["se"]
            from scipy.stats import norm
            z = (b2 - b3) / np.sqrt(s2_ ** 2 + s3_ ** 2)
            rows.append(("S4", "Equality of K4 between destinations already served by the group (ii) and the rest (iii), EV6c (16.1)", "", "", "",
                         round(float(2 * norm.sf(abs(z))), 4), "secondary", "",
                         f"(ii) {b2:+.3f} (SE {s2_:.3f}); (iii) {b3:+.3f} (SE {s3_:.3f}); p of equality of the three groups {pe.iloc[0]['p']:.3f}" if len(pe) else
                         f"(ii) {b2:+.3f}; (iii) {b3:+.3f}"))
    for dep in ("lnX", "lnXL"):
        r = rrow(lambda r, d=dep: r["role"] == "secondary" and r["dep"] == d)
        if r:
            c = r["cells"].get("lnNxPCI6_z")
            if c:
                rows.append(("S5", f"ln N x PCI6_z in column (10e) of 15.2, FE4, CL2, {dep}", round(c[0], 4), round(c[1], 4), f"[{c[0] - 1.96 * c[1]:.4f}, {c[0] + 1.96 * c[1]:.4f}]",
                             round(c[2], 4), "secondary", "", f"N {r['n']:,}"))
    return rows


# ---------------------------------------------------------------------------------------------------------------------
def hs17_primary():
    """The Primary set of the v6 workbook (HS 2017 base), recomputed from the v6 outputs, for the comparison of bases."""
    saved = (V6W.OUT6, V6W.V6)
    V6W.OUT6, V6W.V6 = HS17_OUT6, HS17_V6
    try:
        evs = {f"{l}_{b}": V6W.ev(l, b) for l in ("A", "B") for b in ("main", "chk", "het", "bridge")}
        st_ = {"evs": evs}
        bt = pd.concat([V6W.bridge_table("B", evs["B_bridge"], evs["B_main"], V6W.regs("bridge"), {}),
                        V6W.bridge_table("A", evs["A_bridge"], evs["A_main"], V6W.regs("bridge"), {})])
        st_["dg"] = V6W.dg_verdict(bt)
        rows = V6W.primary_rows(st_)[2]
        chk = evs["A_chk"]
        extra = {v: chk[(chk["variant"] == v) & (chk["outcome"] == "NEWL") & (chk["term"] == "Avg02")] for v in ("without the 2017 cohort", "without DOM")}
    finally:
        V6W.OUT6, V6W.V6 = saved
    return rows, extra


def basecmp_table(state):
    """V7-00 D: the Primary set of v6 on the HS 2017 base against the HS 2007 base."""
    r17, x17 = hs17_primary()
    r07 = V6W.primary_rows(state)[2]
    bc = regs7("basecmp")
    alt = {}
    for r in bc:
        if r["panel"].startswith("D. T2"):
            alt["T2"] = r["cells"].get("RxPCI6")
        elif r["panel"].startswith("D. T3"):
            alt["T3"] = r["cells"].get("RxPCI6")
        elif r["panel"] == "D. T1 with PCI6_alt: S on PCI6_alt":
            alt["T1"] = r["cells"].get("PCI6_alt_z")
        elif r["panel"].startswith("D. T4") and r["dep"] == "lnXL":
            alt["T4 (ln XL)"] = r["cells"].get("lnNxPCI6_alt_z")
        elif r["panel"].startswith("D. T4") and r["dep"] == "lnX":
            alt["T4 (ln X)"] = r["cells"].get("lnNxPCI6_alt_z")
    d17 = {r[0]: r for r in r17}
    rows = []
    for r in r07:
        tag = r[0]
        h = d17.get(tag)
        rows.append({"Test": tag, "Row": r[1], "v6 workbook, HS 2017 base: estimate": h[2] if h else "", "met": h[7] if h else "",
                     "HS 2007 base, corrected index PCI6_z (or no index): estimate": r[2], "SE": r[3], "p": r[5], "met ": r[7], "Notes (HS 2007)": r[8]})
        if tag in ("T1", "T2", "T3"):
            c = alt.get(tag)
            rows.append({"Test": f"{tag}, with PCI6_alt", "Row": "the v6 index (HS 2017, 2018-2024) taken to HS 2007: isolates the change of base",
                         "HS 2007 base, corrected index PCI6_z (or no index): estimate": round(c[0], 4) if c else "", "SE": round(c[1], 4) if c else "",
                         "p": round(c[2], 4) if c else ""})
        if tag == "T4":
            for k in ("T4 (ln X)", "T4 (ln XL)"):
                c = alt.get(k)
                rows.append({"Test": f"{k}, with PCI6_alt", "Row": "column (10), FE4", "HS 2007 base, corrected index PCI6_z (or no index): estimate": round(c[0], 4) if c else "",
                             "SE": round(c[1], 4) if c else "", "p": round(c[2], 4) if c else ""})
    chk7 = state["evs"]["A_chk"]
    for v in ("without the 2017 cohort", "without DOM"):
        a17 = x17[v]
        a07 = chk7[(chk7["variant"] == v) & (chk7["outcome"] == "NEWL") & (chk7["term"] == "Avg02")]
        rows.append({"Test": f"12.2: NEWL {v}", "Row": "N1, R(g), EV2, CL-op, average 0 to 2",
                     "v6 workbook, HS 2017 base: estimate": round(a17["b"].iloc[0], 4) if len(a17) else "",
                     "HS 2007 base, corrected index PCI6_z (or no index): estimate": round(a07["b"].iloc[0], 4) if len(a07) else "",
                     "SE": round(a07["se"].iloc[0], 4) if len(a07) else "", "p": round(a07["p"].iloc[0], 4) if len(a07) else ""})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------------
def ladder_summary(recs):
    """15.6 panel C: rung reached = keeps the sign of L4 with p < 0.10 (CL2) and keeps >= 1/4 of the observations of L4."""
    rows = []
    keyf = lambda r: (r["panel"], r["dep"], r["regs"][0])
    groups = {}
    for r in recs:
        groups.setdefault(keyf(r), {})[r["col"]] = r
    for (panel, dep, reg), rr in groups.items():
        L4 = rr.get("L4")
        if not L4:
            continue
        terms = [v for v in L4["regs"][1:]]
        for t in terms:
            c4 = L4["cells"].get(t)
            if not c4:
                continue
            sgn, n4 = np.sign(c4[0]), L4["n"]

            def reached(rung):
                r = rr.get(rung)
                if not r or t not in r["cells"]:
                    return None
                c = r["cells"][t]
                return bool(np.sign(c[0]) == sgn and c[2] < 0.10 and r["n"] >= n4 / 4)
            trunk = max([k for k in (1, 2, 3, 4) if reached(f"L{k}")], default=0)
            row = {"Panel": panel, "Dependent variable": dep, "Presence": reg, "Term": t, "Sign at L4": "+" if sgn > 0 else "-",
                   "L4 coefficient": c4[0], "L4 p": c4[2], "Last rung reached in the trunk (L1 to L4)": f"L{trunk}" if trunk else "none",
                   "L5 reached": reached("L5"), "Pair x sector branch: last rung reached": "L7" if reached("L7") else ("L6" if reached("L6") else "none"),
                   "L8 reached": reached("L8"), "L9 reached": reached("L9"), "L10 reached": reached("L10"), "L11 reached": reached("L11"),
                   "L12 reached": reached("L12")}
            r4 = reached("L4")
            if not r4:
                row["Reading fixed in advance"] = "does not reach L4: descriptive fact"
            elif reached("L11"):
                row["Reading fixed in advance"] = "reaches L4 and L11: candidate for the effects section" + ("" if reached("L12") else "; cannot be told apart from the prior growth of the cell (L12 not reached)")
            else:
                lost = next((k for k in ("L8", "L9", "L10", "L11") if reached(k) is False), "L11")
                row["Reading fixed in advance"] = f"reaches L4 but not L11: lost at {lost}"
            for k in LADDERS:
                row[f"N {k}"] = rr[k]["n"] if k in rr else None
            rows.append(row)
    return pd.DataFrame(rows)


LADDERS = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9", "L10", "L11", "L12"]


def activity_table():
    """13.10 (V6-28): coverage of the activity codes (Orbis affiliate NAICS and D&B primary NAICS) and the classes."""
    f = W.INT / "wp" / "activity_codes.dta"
    if not f.exists():
        return None, "Not available: data/intermediate/wp/activity_codes.dta (src/17_wp_extract_activity_codes.do) has not been built."
    a = pd.read_stata(f)
    s = pd.read_parquet(W.WP_INT / "v4" / "sector.parquet", columns=["country_orig", "firm", "hs07_6d", "hs2", "ot", "value_fob"])
    s = s[s["hs2"].between(1, 24) & (s["ot"] != "local")]
    s["Tax_ID"] = s["firm"].str.split("|", n=1).str[1]
    cls = pd.read_parquet(V6 / "classes_v6.parquet", columns=["hs", "high_PCI", "rauch_bin_lib", "type"])
    s = s.merge(a, on=["country_orig", "Tax_ID"], how="left").merge(cls, left_on="hs07_6d", right_on="hs", how="left")
    code = s["naics_dnb"].fillna("").where(s["naics_dnb"].fillna("") != "", s["naics_orbis"].fillna(""))
    s["cls"] = np.select([code.str[:2] == "42", code.str[:2].eq("11") | code.str[:3].isin(["311", "312"]), code == ""],
                         ["trader", "producer", "no code"], "other")
    V = s["value_fob"].sum()
    cov = pd.DataFrame([{"Source": src, "MNEs with a code (share)": (s.drop_duplicates("firm")[col].fillna("") != "").mean(),
                         "Share of MNE export value with a code": s.loc[s[col].fillna("") != "", "value_fob"].sum() / V}
                        for src, col in (("D&B primary NAICS", "naics_dnb"), ("Orbis affiliate NAICS", "naics_orbis"))] +
                       [{"Source": "either (D&B first)", "MNEs with a code (share)": (s.drop_duplicates("firm")["cls"] != "no code").mean(),
                         "Share of MNE export value with a code": s.loc[s["cls"] != "no code", "value_fob"].sum() / V}])
    rows = []
    for col in ("high_PCI", "rauch_bin_lib", "type"):
        for g, y in s.groupby(s[col].fillna("Not classified")):
            vy = y["value_fob"].sum()
            r = {"Cut": col, "Group": g, "MNEs": y["firm"].nunique(), "Coverage of the code (share of value)": y.loc[y["cls"] != "no code", "value_fob"].sum() / vy}
            for c in ("trader", "producer", "other", "no code"):
                r[f"{c}: MNEs"] = y.loc[y["cls"] == c, "firm"].nunique()
                r[f"{c}: share of MNE exports"] = y.loc[y["cls"] == c, "value_fob"].sum() / vy
            rows.append(r)
    note = ("Classes: trader = NAICS sector 42; producer = sector 11 and subsectors 311 and 312; other = the rest. The code is that of the legal entity, "
            "not of the product. Descriptive; with coverage below 80 percent of the value it is not interpreted.")
    return {"Coverage": cov, "Classes by group": pd.DataFrame(rows)}, note


def who_B():
    f = V7 / "ev7_B_newfirms.parquet"
    if not f.exists():
        return pd.DataFrame()
    nf = pd.read_parquet(f)
    s = pd.read_stata(V7 / "ev7_B_stk.dta", columns=["cell", "stack", "year", "k", "treat", "inRp", "etype"])
    s = s[(s["inRp"] == 1) & s["k"].between(0, 2) & ((s["treat"] == 0) | (s["etype"] == 2))]
    m = s.merge(nf, on=["cell", "year"], how="inner")
    rows = []
    for (tr, k), x in m.groupby(["treat", "k"]):
        rows.append({"Group": "entered cells (expansion event)" if tr == 1 else "comparison cells", "Event time": k, "New local exporters (firm x stack)": len(x),
                     "NEWL_inc, share": (x["prov"] == "NEWL_inc").mean(), "NEWL_newp, share": (x["prov"] == "NEWL_newp").mean(),
                     "exports again to the destination in t + 1, share": x["persist"].mean(),
                     "Median relative size (first-year exports / cell median)": x["relsize"].median()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------------
# figures
# ---------------------------------------------------------------------------------------------------------------------
XS = {"Tm4": -4, "Tm3": -3, "Tm2": -2, "Tm1": -1, "Tp0": 0, "Tp1": 1, "Tp2": 2, "Tp3": 3, "Tp4": 4}
COL = ["#1f4e79", "#c55a11", "#548235", "#7030a0", "#bf9000", "#2e75b6", "#a50021", "#5b9bd5"]


def draw7(a, sel, series, labeler, figname, panel, figdata):
    """Event-time coefficients -4 to +4; -4, +3, +4 lighter (few cohorts); zero-by-construction terms hollow at 0; base year -1 at 0."""
    keys = list(dict.fromkeys(sel[series]))
    n = len(keys)
    for k, key in enumerate(keys):
        x = sel[sel[series] == key]
        off = (k - (n - 1) / 2) * min(0.12, 0.6 / max(n, 1))
        c = COL[k % len(COL)]
        lab = labeler(key)
        first = False
        if len(x[x["term"].isin(list(XS))]):
            a.errorbar([np.nan], [np.nan], yerr=[0], fmt="o", ms=3.5, lw=0.9, color=c, label=lab)      # legend handle in full tone
        for t, xv in XS.items():
            if t == "Tm1":
                a.plot([xv + off], [0], marker="o", ms=3.5, color=c, mfc="white")
                continue
            z = x[x["term"] == f"{t}_zero"]
            r = x[x["term"] == t]
            light = t in ("Tm4", "Tp3", "Tp4")
            if len(z):
                a.plot([xv + off], [0], marker="o", ms=4, color=c, mfc="white", alpha=0.6)
                continue
            if not len(r) or not np.isfinite(r["b"].iloc[0]) or not (r["se"].iloc[0] > 1e-9):
                continue
            b, se = r["b"].iloc[0], r["se"].iloc[0]
            a.errorbar([xv + off], [b], yerr=[1.96 * se], fmt="o", ms=3.5, lw=0.9, capsize=1.5, color=c, alpha=0.35 if light else 1.0,
                       label=lab if first else None)
            first = False
            figdata.append({"Figure file": figname, "Panel": panel, "Series": lab, "Years since entry": xv, "Coefficient": b,
                            "Lower 95": b - 1.96 * se, "Upper 95": b + 1.96 * se, "Identified by few cohorts": light})
    a.axhline(0, color="grey", lw=0.6, ls="--")
    a.axvline(-0.5, color="grey", lw=0.6, ls="--")
    a.set_xticks(range(-4, 5))
    a.set_xticklabels(["-4", "-3", "-2", "-1\n(base)", "0", "1", "2", "3", "4"], fontsize=6.5)


NOTE_WIN = ("Coefficients -4, +3 and +4 in a lighter tone: identified by few cohorts (one in +4, two in +3, up to three in -4). Hollow markers at 0: base "
            "year (-1) and coefficients that are zero by construction. Bars: 95 percent intervals.")


def grid7(panels, ncols, folder, fname, title, note, index, figdata, what, size=None):
    plt = B._plt()
    nrows = int(np.ceil(len(panels) / ncols))
    size = size or (5.2 * ncols, 3.6 * nrows + 1.2)
    fig, ax = plt.subplots(nrows, ncols, figsize=size, squeeze=False)
    handles = None
    for i, (sel, series, labeler, sub, ylab) in enumerate(panels):
        a = ax[i // ncols][i % ncols]
        draw7(a, sel, series, labeler, fname, sub, figdata)
        a.set_title(sub, fontsize=8.5)
        a.set_ylabel(ylab, fontsize=7)
        h = a.get_legend_handles_labels()
        if handles is None or len(h[0]) > len(handles[0]):
            handles = h
    for j in range(len(panels), nrows * ncols):
        ax[j // ncols][j % ncols].axis("off")
    if handles and len(handles[0]) > 1:
        fig.legend(*handles, loc="lower center", ncol=min(4, len(handles[0])), frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, 0.5 / size[1]))
    fig.suptitle(title, fontsize=10.5)
    fig.text(0.01, 0.005, note + " " + NOTE_WIN, fontsize=6.3, wrap=True)
    fig.tight_layout(rect=(0, 1.0 / size[1], 1, 1 - 0.35 / size[1]))
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{fname}.pdf")
    fig.savefig(folder / f"{fname}.png", dpi=130)
    plt.close(fig)
    index.append({"Folder": str(folder.relative_to(NOTES)).replace("\\", "/"), "File": f"{fname}.png and .pdf", "Title": title, "What it shows": what})


def dotplot(rows, folder, fname, title, xlab, index, figdata, what):
    """Averages with 95 percent intervals, one row per variant."""
    if not len(rows):
        return
    plt = B._plt()
    rows = rows.reset_index(drop=True)
    fig, a = plt.subplots(figsize=(8.5, 0.32 * len(rows) + 1.6))
    a.errorbar(rows["b"], range(len(rows)), xerr=1.96 * rows["se"], fmt="o", color="#1f4e79", ms=4, capsize=2)
    a.set_yticks(range(len(rows)))
    a.set_yticklabels([str(s)[:70] for s in rows["label"]], fontsize=6.8)
    a.invert_yaxis()
    a.axvline(0, color="grey", ls="--", lw=0.6)
    a.set_xlabel(xlab, fontsize=8)
    a.set_title(title, fontsize=10)
    fig.tight_layout()
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{fname}.pdf")
    fig.savefig(folder / f"{fname}.png", dpi=130)
    plt.close(fig)
    for _, r in rows.iterrows():
        figdata.append({"Figure file": fname, "Panel": "", "Series": r["label"], "Coefficient": r["b"], "Lower 95": r["b"] - 1.96 * r["se"],
                        "Upper 95": r["b"] + 1.96 * r["se"]})
    index.append({"Folder": str(folder.relative_to(NOTES)).replace("\\", "/"), "File": f"{fname}.png and .pdf", "Title": title, "What it shows": what})


def sel(d, **flt):
    if not len(d):
        return d
    x = d
    for k, v in flt.items():
        x = x[x[k].isin(v)] if isinstance(v, (list, tuple, set)) else x[x[k] == v]
    return x


def figures_v7(E, figdata, index):
    from wp_agro_v7_est import LADDER  # noqa: F401  (import check only)
    main = FIG7
    var = FIG7 / "variants"
    A, Bm = E["A_rpmain"], E["B_dmain"]
    # v7_fig1: N1 with R(g) and with R+(g)
    v6A = E["v6_A_main"]
    panels = []
    for y in ("NEWL", "anyXL"):
        x = pd.concat([sel(v6A, outcome=y, est="ols", variant="main").assign(series="R(g)"), sel(A, outcome=y, est="ols", variant="main").assign(series="R+(g)")])
        panels.append((x, "series", lambda k: {"R(g)": "R(g): exports in g - 1 and g - 2", "R+(g)": "R+(g): also exports in g (comparison cells)"}[k], name(y), OUTN[y][1]))
    grid7(panels, 2, main, "v7_fig1_symmetric_rule", "Product cells: new local exporters and local exports with R(g) and with R+(g)",
          "Aligned stacks, EV2 (cell and origin x year by stack), clusters by product cell. Under R+(g) local firms export in k = 0 in every comparison cell, "
          "so the anyXL coefficient of k = 0 is not interpreted (K3 is the average of k = 1 and 2); under R(g) anyXL at k = -2 is zero by construction.",
          index, figdata, "V7-02: K2 (NEWL) and K3 (anyXL, years 1 and 2).")
    # v7_fig2: leave one out
    loo = desc7("race4").get("leave_one_out")
    if loo is not None and len(loo):
        for dep in ("ln X", "ln XL"):
            x = loo[loo["Dependent variable"] == dep].rename(columns={"Coefficient of ln N x PCI4A_z": "b", "SE (CL2)": "se"}).assign(
                label=lambda z: z["Excluded"].str.replace("product ", "without HS ").str.replace("origin ", "without "))
            dotplot(x, main, f"v7_fig2_leave_one_out_{dep.replace(' ', '')}", f"Leave one out: {dep} on ln N and ln N x PCI4A_z, FE4",
                    "Coefficient of ln N x PCI4A_z (95 percent interval, CL2)", index, figdata, "V7-06: the ten largest products and the nine origins, one at a time.")
    # v7_fig3: heterogeneity N1 and N6
    for lev, h in (("A", E["A_het7"]), ("B", E["B_het7"])):
        if not len(h):
            continue
        outs = ("NEWL", "anyXL", "lnX") if lev == "A" else ("NEWL", "lnNL", "lnX")
        rows = []
        for y in outs:
            term = "Avg12" if y == "anyXL" else "Avg02"
            x = sel(h, outcome=y, term=term, clus="CL-op" if lev == "A" else "CL-B")
            x = x[~x["group"].isin(["all groups", "all"])]
            rows.append(x.assign(label=lambda z, yy=y: name(yy)[:28] + " | " + z["variant"] + ": " + z["group"]))
        r = pd.concat(rows)
        dotplot(r, main, f"v7_fig3_heterogeneity_{lev}", f"{LEV[lev]}: average effect by product group (R+(g))", "Average effect (years 0 to 2; anyXL 1 and 2)",
                index, figdata, "V7-08: one estimation per cut and outcome, Treat x event time x group.")
    # v7_fig4: destination pattern NEWL EV6, EV6c, EV6h
    fe = E["B_dfe"]
    x = pd.concat([sel(Bm, outcome="NEWL", est="ols", variant="main").assign(series="EV6"),
                   sel(fe, outcome="NEWL", variant="main", fe="EV6c").assign(series="EV6c"), sel(fe, outcome="NEWL", variant="main", fe="EV6h").assign(series="EV6h")])
    grid7([(x, "series", lambda k: EVFE_B.get(k, k), "New local exporters, expansion event", OUTN["NEWL"][1])], 1, main, "v7_fig4_destination_pattern",
          "Destination cells: new local exporters after an MNE adds the destination, three sets of fixed effects", "R+(g), clusters CL-B.", index, figdata,
          "V7-09: K4 (EV6c) and S2 (EV6h).", size=(8, 5.4))
    # v7_fig5: by type of destination
    g = E["B_dgrp"]
    panels = []
    for f_ in ("EV6", "EV6c"):
        x = sel(g, variant="dgroup", outcome="NEWL", fe=f_)
        x = x[x["group"].str.startswith("(")]
        panels.append((x, "group", lambda k: k, f"New local exporters by destination, {f_}", OUTN["NEWL"][1]))
    grid7(panels, 2, main, "v7_fig5_destination_types", "Destination cells: new local exporters by type of destination",
          "(i) country of the parent of the entrant; (ii) destination the group already served from another origin before g; (iii) the rest. R+(g), CL-B.",
          index, figdata, "V7-09 C: S4 compares (ii) and (iii) with EV6c.")
    # v7_fig6 and 7: second MNE, last MNE leaves; ring
    panels = []
    for blk, lab in (("A_second", "Second MNE"), ("A_last", "Last MNE leaves")):
        for y in ("lnX", "lnXL", "anyXL"):
            x = sel(E[blk], outcome=y, group="all")
            if len(x):
                panels.append((x.assign(series="b"), "series", lambda k: "", f"{lab}: {name(y)}", OUTN[y][1]))
    if panels:
        grid7(panels, 3, main, "v7_fig6_second_and_last_MNE", "Product cells: the second MNE arrives, and the last MNE leaves",
              "Second MNE: controls with exactly one MNE in every stack year. Last MNE leaves: controls with an MNE in every stack year. EV2, CL-op.",
              index, figdata, "V6-21 and V6-30 (second tier).")
    r = E["A_ring"]
    panels = []
    for rule in ("R(g)", "R+(g)"):
        for y in ("ring_NL", "ring_NEWL"):
            x = sel(r, outcome=y, rule=rule)
            x = x[x["variant"].str.startswith("ring")]
            panels.append((x, "variant", lambda k: k, f"{rule}: {name(y)}", "Change"))
    grid7(panels, 2, main, "v7_fig7_ring", "Product cells: local exporters of the other HS6 products of the same heading (ring)",
          "EV2, clusters by origin x heading (CL-oh).", index, figdata, "V6-19 (second tier).")
    # ---- V7-11 variants: (a) to (d) for the five N1 outcomes and the three N6 outcomes
    r0 = E["A_r0std"]
    chk, coh = E["A_rpchk"], E["A_rpcohort"]
    for y in ("NEWL", "anyXL", "lnXL", "lnX", "NL"):
        # (a) estimators, R0
        x = r0[(r0["outcome"] == y) & (r0["est"].isin(["twfe", "cs", "sa", "bjs", "dcdh"]))].copy() if len(r0) else pd.DataFrame()
        if len(x):
            x = x[x["term"].isin(XS)]
        st0 = sel(chk, outcome=y, variant="(b) rule", rule="R0").assign(est="stacked")
        x = pd.concat([x, st0]) if len(x) else st0
        if len(x):
            grid7([(x, "est", lambda k: {"twfe": "OLS, cell + origin x year", "cs": "Callaway and Sant'Anna, never treated (no origin x year)",
                                          "sa": "Sun and Abraham", "bjs": "Borusyak, Jaravel and Spiess", "dcdh": "de Chaisemartin and D'Haultfoeuille",
                                          "stacked": "Stacked, aligned (same sample)"}.get(k, k), name(y), OUTN[y][1])], 1, var, f"v7_ev_A_{y}_a",
                  f"Product cells, no prior-history rule (R0): {name(y)} by estimator",
                  "R0: cells at risk (no MNE in 2012-2013), cohorts 2014-2018, never treated controls. Origin x year enters as fixed effects in OLS, SA, BJS "
                  "and the stacked estimator, as nonparametric trends in dCDH; csdid does not admit it.", index, figdata, "V7-11 (a).", size=(8.5, 5.6))
        # (b) rules
        x = sel(chk, outcome=y, variant="(b) rule")
        grid7([(x, "rule", lambda k: k, name(y), OUTN[y][1])], 1, var, f"v7_ev_A_{y}_b", f"Product cells: {name(y)} by comparison rule",
              "Aligned stacks, EV2, CL-op.", index, figdata, "V7-11 (b).", size=(8.5, 5.4))
        # (c) fixed effects
        x = pd.concat([sel(A, outcome=y, est="ols", variant="main").assign(fe="EV2"), sel(chk, outcome=y, variant="(c) fixed effects")])
        grid7([(x, "fe", lambda k: EVFE_A.get(k, k), name(y), OUTN[y][1])], 1, var, f"v7_ev_A_{y}_c", f"Product cells: {name(y)} by fixed effects, R+(g)",
              "Aligned stacks, CL-op.", index, figdata, "V7-11 (c).", size=(8.5, 5.4))
        # (d) cohorts
        x = sel(coh, outcome=y)
        x = x[x["term"].str.match(r"^T[mp]\d_c20\d\d$")].copy()
        if len(x):
            x["series"] = x["term"].str[-4:]
            x["term"] = x["term"].str[:3]
        grid7([(x, "series", lambda k: f"cohort {k}", name(y), OUTN[y][1])], 1, var, f"v7_ev_A_{y}_d", f"Product cells: {name(y)} by entry cohort, R+(g)",
              "One estimation with Treat x event time x cohort, EV2, CL-op.", index, figdata, "V7-11 (d).", size=(8.5, 5.4))
    vB, cB, dfe = E["B_var"], E["B_rpcohort"], E["B_dfe"]
    for y in ("NEWL", "lnNL", "lnX"):
        grid7([(sel(vB, outcome=y, variant="(b) rule"), "rule", lambda k: k, name(y), OUTN[y][1])], 1, var, f"v7_ev_B_{y}_b",
              f"Destination cells, expansion event: {name(y)} by comparison rule", "Aligned stacks, EV6, CL-B.", index, figdata, "V7-11 (b).", size=(8.5, 5.4))
        x = pd.concat([sel(vB, outcome=y, variant="(c) fixed effects"), sel(Bm, outcome=y, est="ols", variant="main").assign(fe="EV6"),
                       sel(dfe, outcome=y, variant="main", fe="EV6c"), sel(dfe, outcome=y, variant="main", fe="EV6h")])
        grid7([(x, "fe", lambda k: EVFE_B.get(k, k), name(y), OUTN[y][1])], 1, var, f"v7_ev_B_{y}_c", f"Destination cells, expansion event: {name(y)} by fixed effects, R+(g)",
              "Aligned stacks, CL-B.", index, figdata, "V7-11 (c).", size=(8.5, 5.4))
        x = sel(cB, outcome=y)
        x = x[x["term"].str.match(r"^T[mp]\d_c20\d\d$")].copy()
        if len(x):
            x["series"] = x["term"].str[-4:]
            x["term"] = x["term"].str[:3]
        grid7([(x, "series", lambda k: f"cohort {k}", name(y), OUTN[y][1])], 1, var, f"v7_ev_B_{y}_d", f"Destination cells, expansion event: {name(y)} by cohort, R+(g)",
              "Treat x event time x cohort, EV6, CL-B.", index, figdata, "V7-11 (d).", size=(8.5, 5.4))
    # (e) all outcomes, (f) placebo against the real event
    for lev, d, outs, plcd in (("A", A, ["anyXL", "lnXL", "XL_ppml", "lnX", "NL", "lnNL", "NEWL", "EXITL", "SURVL", "N", "D"], E["A_rpplc"]),
                               ("B", Bm, ["lnX", "lnXL", "lnNL", "anyXL", "NEWL", "NEWL_inc", "NEWL_newp", "NL", "N", "D"], E["B_rpplc"])):
        panels = [(sel(d, outcome=y, variant="main").assign(series=lambda z: z["est"]), "series", lambda k: {"ols": "OLS", "ppml": "PPML"}.get(k, k), name(y), OUTN.get(y, (y, ""))[1])
                  for y in outs if len(sel(d, outcome=y, variant="main"))]
        grid7(panels, 4, var, f"v7_ev_{lev}_all_e", f"{LEV[lev]}: every outcome, R+(g)", "Aligned stacks, main fixed effects and cluster of the level.", index, figdata, "V7-11 (e).")
        short = ["lnX", "lnXL", "lnNL", "anyXL", "NEWL"]
        panels = []
        for y in short:
            real = sel(d, outcome=y, variant="main", est="ols").assign(series="real event")
            pl = sel(plcd, outcome=y) if lev == "A" else sel(plcd, outcome=y, fe="EV6")
            panels.append((pd.concat([real, pl.assign(series="placebo at g - 3")]), "series", lambda k: k, name(y), OUTN[y][1]))
        grid7(panels, 3, var, f"v7_ev_{lev}_all_f", f"{LEV[lev]}: placebo at g - 3 against the real event", "Placebo: event moved to g - 3 (cohorts 2017 and 2018), "
              "years before g, R+(g - 3) in both groups.", index, figdata, "V7-11 (f).")
    # (g) by group
    for lev, h, outs in (("A", E["A_het7"], ("NEWL", "anyXL", "lnX")), ("B", E["B_het7"], ("NEWL", "lnNL", "lnX"))):
        for y in outs:
            panels = []
            for cut in ("high_PCI", "cx_t13", "type", "rauch_bin_lib", "stage_KL"):
                x = sel(h, outcome=y, variant=cut, clus="CL-op" if lev == "A" else "CL-B")
                x = x[~x["group"].isin(["all groups", "all"])]
                panels.append((x, "group", lambda k: str(k)[:30], cut, OUTN[y][1]))
            grid7(panels, 3, var, f"v7_ev_{lev}_{y}_g", f"{LEV[lev]}: {name(y)} by product group, R+(g)", "One estimation per cut, Treat x event time x group.",
                  index, figdata, "V7-11 (g).")
    # (h) without each origin, (i) summary of variants
    for lev, d in (("A", chk), ("B", E["B_dE"])):
        x = sel(d, outcome="NEWL", term="Avg02")
        x = x[x["variant"].str.startswith("without ") & (x["variant"].str.len() <= 11)]
        dotplot(x.assign(label=x["variant"]), var, f"v7_ev_{lev}_NEWL_h", f"{LEV[lev]}: new local exporters without each origin", "Average 0 to 2",
                index, figdata, "V7-11 (h).")
    for lev in ("A", "B"):
        pool = [E[k] for k in E if k.startswith(f"{lev}_") and isinstance(E[k], pd.DataFrame) and len(E[k]) and "outcome" in E[k]]
        if not pool:
            continue
        x = pd.concat(pool)
        x = x[(x["outcome"] == "NEWL") & (x["term"] == "Avg02") & x["group"].isin(["all"])]
        x = x.drop_duplicates(["block", "rule", "variant", "est", "fe", "clus"])
        dotplot(x.assign(label=x["block"] + " | " + x["rule"] + " | " + x["variant"] + " | " + x["est"] + " | " + x["fe"] + " | " + x["clus"]), var,
                f"v7_ev_{lev}_NEWL_i", f"{LEV[lev]}: new local exporters, average 0 to 2, in every variant", "Average 0 to 2", index, figdata, "V7-11 (i).")


def figures_all(sheets_ev, figdata, index):
    """One figure for every other event-study estimation of the workbook: per sheet and variant, one panel per outcome."""
    root = FIG7 / "all_event_studies"
    for sheet, d in sheets_ev:
        if not len(d):
            continue
        d = d.copy()
        coh = d["term"].str.match(r"^T[mp]\d_c20\d\d$")          # cohort coefficients: one series per cohort
        if coh.any():
            d.loc[coh, "group"] = "cohort " + d.loc[coh, "term"].str[-4:]
            d.loc[coh, "term"] = d.loc[coh, "term"].str[:3]
        sub = d[d["term"].isin(list(XS) + [f"{t}_zero" for t in XS])]
        gcols = [c for c in ("rule", "variant", "fe", "clus", "est") if c in sub]
        for k, (key, x) in enumerate(sub.groupby(gcols, sort=False)):
            outs = list(dict.fromkeys(x["outcome"]))
            ser = "group" if x["group"].nunique() > 1 else None
            panels = []
            for y in outs:
                z = x[x["outcome"] == y]
                if ser:
                    z = z[~z["group"].isin(["all groups"])]
                panels.append((z.assign(series=z["group"] if ser else "b"), "series", (lambda g: str(g)[:30]) if ser else (lambda g: ""), name(y), OUTN.get(y, (y, ""))[1]))
            fname = re.sub(r"[^A-Za-z0-9]+", "_", f"{sheet[:5]}_{k:02d}_{'_'.join(str(v) for v in (key if isinstance(key, tuple) else (key,)))}")[:90]
            grid7(panels, min(4, len(panels)), root / re.sub(r"[^A-Za-z0-9.]+", "_", sheet), fname, f"{sheet}: {' | '.join(str(v) for v in (key if isinstance(key, tuple) else (key,)))}",
                  "Event-time coefficients of the estimation named in the title; see the sheet for the sample and fixed effects.", index, figdata,
                  f"Every event-time coefficient of sheet {sheet}.")


def figures_trend(E, figdata, index):
    """v7_fig8: the key event paths without trend and with the two trends; every trend estimation in all_event_studies/17.x."""
    T = E["T"]
    lab = lambda k: TRENDS[k]
    panels = []
    for y, base, k, flt in (("NEWL", E["A_rpmain"], ("A", "rpmain"), {"variant": "main", "est": "ols", "rule": "R+(g)"}),
                            ("anyXL", E["A_rpmain"], ("A", "rpmain"), {"variant": "main", "est": "ols", "rule": "R+(g)"}),
                            ("NEWL", E["v6_A_main"], ("A", "rpmain"), {"variant": "main", "est": "ols"}),
                            ("NEWL", E["B_dfe"], ("B", "dfe"), {"variant": "main", "fe": "EV6c"})):
        parts = [sel(base, outcome=y, **flt).assign(series="none")]
        for t in ("lt", "pt"):
            f = dict(flt)
            if k == ("A", "rpmain") and base is E["v6_A_main"]:
                f["rule"] = "R(g)"
            parts.append(sel(T.get((k[0], k[1], t), pd.DataFrame()), outcome=y, **f).assign(series=t) if len(T.get((k[0], k[1], t), pd.DataFrame())) else pd.DataFrame())
        x = pd.concat([q for q in parts if len(q)])
        title = {0: "K2: new local exporters, product cells, R+(g)", 1: "K3: local exports (anyXL), product cells, R+(g)",
                 2: "T5: new local exporters, product cells, R(g)", 3: "K4: new local exporters, destination cells, EV6c"}[len(panels)]
        panels.append((x, "series", lab, title, OUTN[y][1]))
    grid7(panels, 2, FIG7, "v7_fig8_linear_trends", "Event studies without and with a cell linear trend",
          "Full-window trend: cell x stack slopes absorbed with the event dummies, reference years -1 and -4 (no coefficient at -4). Pre-entry trend: "
          "the slope of each cell x stack is estimated on its untreated years (comparison cells: every year; entered cells: years before entry) and "
          "subtracted before the event study.", index, figdata, "Trend robustness (2026-12-01) of K2, K3, T5 and K4.")
    sheets = []
    for l, bl in TBLOCKS.items():
        for b in bl:
            for t in ("lt", "pt"):
                d = T.get((l, b, t), pd.DataFrame())
                if len(d):
                    sheets.append((f"17 {l} {b} {t}", tlab(d, t).drop(columns=[c for c in ("level", "trend") if c in d])))
    figures_all(sheets, figdata, index)


# ---------------------------------------------------------------------------------------------------------------------
def build_hook7(E, state, hook6):
    def hook(new, put_df, put_rows, text_sheet, wb):
        longs = hook6(new, put_df, put_rows, text_sheet, wb)
        for o in longs:
            o.setdefault("Block", "")
        U7 = E["U7"]
        # ---- additions to inherited sheets (V7-01)
        ws = wb["10.2 Universe and support"]
        put_desc(ws, {"Added in v7 (V7-01 point 7): first entries at the origin x chapter, origin x type of production and origin-destination pair levels": U7["block2_levels"],
                      "Added in v7 (V7-01 point 8): first entries with R(g) in codes with hs_chg = 1, by cohort": U7["block4_hs_chg"],
                      "Added in v7 (V7-01 point 8): new local exporters at k = 0 in entered cells with R(g), and the part in hs_chg codes": U7["block4_newl_k0"],
                      "Added in v7: thresholds on the HS 2007 base": U7["thresholds"]})
        ws = wb["12.5 Heterogeneity"]
        het = pd.concat([E["v6_A_het"].assign(level="A"), E["v6_B_het"].assign(level="B")])
        bm = het[het["term"] == "base_mean_treated"][["level", "variant", "clus", "outcome", "group", "b", "N", "ntreat"]].rename(
            columns={"b": "mean in g - 1, entered cells", "N": "cell-stack pairs", "ntreat": "entered cells"})
        put_desc(ws, {"Added in v7 (V7-01 point 6): baseline means by group": bm})
        ws = wb["12.4 Bridge to regressions"]
        p5 = het[(het["variant"] == "high_PCI6") & (het["term"] == "Avg02")][["level", "clus", "outcome", "group", "b", "se", "p"]]
        put_desc(ws, {"Added in v7 (V7-01 point 9): P5 by group (average 0 to 2 of the event study with Treat x k x high_PCI6, sheet 12.5)": p5,
                      "P1 and P4 by group": "are in the table of completing estimations above (variants 'P1 x high_PCI6' and 'P4 x high_PCI6')."})
        inf = desc7("infer").get("inference")
        if inf is not None:
            put_desc(wb["12.2 New exporters, checks"], {"Added in v7 (V6-31): alternative inference for NEWL with R(g)": inf[inf["Rule"] == "R(g)"]})
        # ---- 10.4
        chk = pd.read_parquet(W.WP_INT / "hs07_check.parquet")
        chk = chk[chk["year"].between(2012, 2018) & ~chk["country_orig"].isin(W.EXCLUDED_ORIGINS_SF)]
        conv = pd.read_parquet(W.WP_INT / "hs07_converted.parquet")
        conv = conv[conv["year"].between(2012, 2018) & ~conv["country_orig"].isin(W.EXCLUDED_ORIGINS_SF)]
        rule = pd.read_parquet(W.WP_INT / "hs6_agro_classification_rule.parquet")
        D6 = pickle.load(open(V6 / "classes_v6_desc.pkl", "rb"))
        eq = pd.DataFrame([("PCI6_hs17 (OEC HS 2017, 2018-2024)", "PCI6_hs07 (OEC HS 2007, 2012-2018): the six-digit index of the round"),
                           ("PCI6_hs12 (control)", "PCI6_alt (the v6 index taken to HS 2007): control"), ("PCI4_hs17", "PCI4_hs07"),
                           ("ubiq_hs17", "ubiq_hs07 (BACI HS 2007, 2012-2018)"), ("PCI6_z, high_PCI6, PCI4_z, PCI6_dev, ubiq_z", "same names, recomputed with the HS 2007 columns"),
                           ("hs_n1", "hs_chg"), ("rauch_bin_*, type, stage, capital per worker and the rest", "same names, in HS 2007")],
                          columns=["v6 workbook (HS 2017)", "v7 workbook (HS 2007)"])
        U6 = pickle.load(open(V6 / "ev6_universe.pkl", "rb"))
        cls = pd.read_parquet(V6 / "classes_v6.parquet")
        put_df(new("10.4 HS 2007 base", "Check of the HS revision by origin and year, classifications in HS 2007, universe, comparison of bases", "V7-00"),
               "The HS 2007 base (V7-00). Role: descriptive (A to C) and diagnostic (D).",
               [("A. Check of the revision by origin and year (nine origins, 2012-2018): codes exclusive to HS 2007, later codes, the case and the value converted", chk),
                ("A. Codes converted to HS 2007, with the code each one went to (2012-2018)", conv),
                ("A. Agricultural products in HS 2007", pd.DataFrame([{"HS 2007 agricultural products exported 2012-2018": len(cls), "HS 2017 products in v6": 860}])),
                ("B. Classifications in HS 2007: how each column was taken to HS 2007 (one row per code)", rule),
                ("B. Coverage of the complexity and ubiquity columns", D6.get("coverage")), ("B. PCI6_alt: HS 2007 products that average several HS 2017 codes", D6.get("hs12_mapping")),
                ("B. Spearman correlations", D6.get("spearman")), ("B. Equivalences with the columns of v6", eq),
                ("B. Cuts and scales", pd.DataFrame([D6.get("meta", {})])),
                ("C. Universe on the HS 2007 base: cells by status and level", U6.get("status")),
                ("C. Comparison cells lost with R+(g), product cells", U7.get("Rplus_lost_A")), ("C. Comparison cells lost with R+(g), destination cells", U7.get("Rplus_lost_B")),
                ("C. Thresholds: heading level (150), second MNE and last MNE leaves (300)", U7.get("thresholds")),
                ("D. Comparison of bases: the Primary set of v6 on the HS 2017 base and on the HS 2007 base", basecmp_table(state))],
               "Step 1: the exports in HS 2007 (later codes taken backward with the UNSD conversion tables; no code converted forward). Step 2: each classification "
               "taken to HS 2007 with one row per code before the merge (continuous: simple average of the linked codes; categorical: most frequent category, "
               "ties to the largest world trade). Every inherited sheet of this workbook is estimated on this base.")
        longs += longs_regs7(regs7("basecmp"), "10.4 HS 2007 base")
        # ---- 13.x second tier
        info = lambda req, smp, fe, cl, role: [f"Request: {req}. Sample: {smp}. Fixed effects: {fe}. Cluster: {cl}. Role: {role}."]
        for blk, sheet, what, req, smp in (("A_ring", "13.1 Ring of neighbours (HS4)", "Local exporters of the other HS6 of the heading", "V6-19", "stacks of V6-11, R(g) and R+(g)"),
                                           ("A_decomp", "13.2 New exporters, parts", "The parts of NEWL", "V6-20", "stacks of V6-11, R(g) and R+(g)"),
                                           ("A_second", "13.3 Second MNE", "The second MNE arrives", "V6-21", "treated: one MNE in g - 2 and g - 1, two or more in g; controls: exactly one MNE in every stack year"),
                                           ("A_last", "13.12 Last MNE leaves", "The last MNE leaves", "V6-30", "treated: MNE in g - 2 and g - 1, none in g and g + 1; controls: an MNE in every stack year")):
            d = E[blk]
            ws = new(sheet, what, req)
            put_rows(ws, render_ev7(d, f"{what} ({req})", info(req, smp, "EV2", "CL-op (ring: CL-oh)", "exploratory")))
            longs += ev7_longs(d, sheet, req, lambda r: "exploratory", "A")
        for sheet, what, req, steps in (("13.4 Leads and lags", "Leads and lags of D and of the change in ln N", "V6-22", ("13.4",)),
                                        ("13.5 Destination traits", "High-income and Latin American destinations", "V6-23", ("13.5",)),
                                        ("13.6 Complexity within stage", "Stage x high_PCI (C1)", "V6-24", ("13.6",)),
                                        ("13.7 Position in the chain", "processing_degree_v2 (BICO not available)", "V6-25", ("13.7",)),
                                        ("13.8 Foreign and domestic", "DF and DD together", "V6-26", ("13.8",)),
                                        ("13.9 Parent market", "Dhome and Dothm", "V6-27", ("13.9",)),
                                        ("13.11 Top 20 groups", "D20 and Doth", "V6-29", ("13.11",))):
            rr = [r for r in regs7("tier2") if r["sheet"] in steps]
            ws = new(sheet, what, req)
            put_rows(ws, V6W.render_regs(rr, f"{what} ({req})", info(req, "odpy cells (opy for location)", "FE3 to FE6 (as stated)", "CL2 or CL-od (as stated)", "exploratory")))
            dd = desc7("tier2")
            extra = {"13.7 Position in the chain": {"bico": dd.get("bico", "")}, "13.9 Parent market": {"Share of MNE exports that goes to the country of the parent": dd.get("parent_market")},
                     "13.11 Top 20 groups": {"The twenty groups": dd.get("top20_groups")}}.get(sheet)
            if extra:
                put_desc(ws, extra)
            longs += longs_regs7(rr, sheet)
        act, note = activity_table()
        put_df(new("13.10 MNE activity", "Activity of the MNE: trader, producer, other", "V6-28"), "Activity of the MNE (V6-28). Role: descriptive.",
               [(k, v) for k, v in (act or {}).items()], note)
        # ---- 14.1
        A = E["A_rpmain"]
        v6A = E["v6_A_main"]
        v6ref = {y: tuple(r[["b", "se", "p"]]) for y in set(v6A["outcome"]) for r in [avg(v6A, y, variant="main", est="ols")] if r is not None} if len(v6A) else {}
        ws = new("14.1 Symmetric rule", "N1 with R+(g): K2, K3, S3, robustness, HonestDiD, V6-31 with R+(g)", "V7-02, V6-31")
        put_rows(ws, render_ev7(A, "Product cells with the symmetric rule R+(g) (V7-02): K2 = NEWL average 0 to 2; K3 = anyXL average of k = 1 and 2",
                                info("V7-02", "aligned stacks, R+(g)", "EV2", "CL-op (variants CL-hs6, CL-hs4)", "primary in the rows K2 and K3; exploratory for the rest"),
                                v6ref=v6ref))
        rob = E["A_rpchk"]
        rows_def = [("K2: main", A, "NEWL", "Avg02", {"variant": "main", "est": "ols"}), ("EV8", rob, "NEWL", "Avg02", {"variant": "EV8"}),
                    ("EV9 (S3)", rob, "NEWL", "Avg02", {"variant": "EV9"}), ("without the 2017 cohort", rob, "NEWL", "Avg02", {"variant": "without the 2017 cohort"})]
        rows_def += [(v, rob, "NEWL", "Avg02", {"variant": v}) for v in sorted(set(rob["variant"])) if v.startswith("without ") and v != "without the 2017 cohort"] if len(rob) else []
        rows_def += [("cluster CL-hs6", A, "NEWL", "Avg02", {"variant": "cluster HS6 product"}), ("cluster CL-hs4", A, "NEWL", "Avg02", {"variant": "cluster HS4 heading"}),
                     ("PPML", A, "NEWL", "Avg02", {"variant": "PPML"}), ("NEWL_h", rob, "NEWL_h", "Avg02", {"variant": "NEWL_h (new to the heading)"}),
                     ("NEWL clean", rob, "NEWL_clean", "Avg02", {"variant": "NEWL_clean (without big and dest_subset)"}),
                     ("fixed composition", rob, "NEWL", "Avg02", {"variant": "fixed composition"}), ("placebo at g - 3, R+(g - 3)", E["A_rpplc"], "NEWL", "Avg02", {}),
                     ("K3: anyXL, k = 1 and 2", A, "anyXL", "Avg12", {"variant": "main", "est": "ols"}), ("K3 with CL-hs6", A, "anyXL", "Avg12", {"variant": "cluster HS6 product"}),
                     ("K3 with CL-hs4", A, "anyXL", "Avg12", {"variant": "cluster HS4 heading"}), ("placebo of anyXL (k = 1, 2)", E["A_rpplc"], "anyXL", "Avg12", {})]
        sup = rob[rob["variant"] == "support"] if len(rob) else pd.DataFrame()
        put_desc(ws, {"Robustness of K2 and K3 under R+(g), one row per variant": summary_table(A, rows_def),
                      "Support of EV8 and EV9 under R+(g) (ntreat of nclus entered cells have a comparison cell of the same heading / product)": sup[["term", "ntreat", "nclus"]] if len(sup) else None,
                      "Comparison cells lost in each stack with R+(g)": U7.get("Rplus_lost_A"),
                      "HonestDiD for K2 and K3 (and K4 in destination cells)": honest7(),
                      "V6-31 with R+(g): alternative inference for NEWL": inf[inf["Rule"] == "R+(g)"] if inf is not None else None})
        longs += ev7_longs(A, "14.1 Symmetric rule", "V7-02",
                           lambda r: "primary" if (r["variant"] == "main" and r["est"] == "ols" and ((r["outcome"] == "NEWL" and r["term"] == "Avg02") or (r["outcome"] == "anyXL" and r["term"] == "Avg12")))
                           else ("robustness" if r["outcome"] in ("NEWL", "anyXL") else "exploratory"), "A")
        longs += ev7_longs(rob, "14.1 Symmetric rule", "V7-02", lambda r: "secondary" if (r["variant"] == "EV9" and r["outcome"] == "NEWL") else "robustness", "A")
        longs += ev7_longs(E["A_rpplc"], "14.1 Symmetric rule", "V7-02", lambda r: "robustness", "A")
        # ---- 14.2
        nh = E["A_newlh"]
        ws = new("14.2 New exporters by heading", "NEWL_h with R(g) and R+(g), by cohort", "V7-03")
        put_rows(ws, render_ev7(nh[~nh["term"].str.contains("_c20|AvgW")] if len(nh) else nh, "New local exporters new to the heading (V7-03)",
                                info("V7-03", "aligned stacks", "EV2", "CL-op", "robustness")))
        put_desc(ws, {"By cohort": nh[nh["term"].str.contains("_c20|AvgW")][["rule", "variant", "term", "b", "se", "p", "N", "ntreat"]] if len(nh) else None})
        longs += ev7_longs(nh, "14.2 New exporters by heading", "V7-03", lambda r: "robustness", "A")
        # ---- 14.3
        put_df(new("14.3 HS revisions", "Products with changes between HS revisions (hs_chg)", "V7-04"), "Products with changes between HS revisions (V7-04). Role: descriptive.",
               [("(a) The check of the revision by origin and year is in 10.4 (panel A)", None), ("(b) hs_chg: products and share in exports", U7.get("hs_chg_products")),
                ("(b) Entered and comparison cells with hs_chg = 1, by stack (A = product cells, B = destination cells)", U7.get("hs_chg_cells")),
                ("(c) First entries by year and origin, products with and without hs_chg", U7.get("hs_chg_first_entries")),
                ("(c) New local exporters by year and origin, products with and without hs_chg", U7.get("hs_chg_newl"))])
        # ---- 14.4
        r0 = E["A_r0std"]
        tab_a = r0[r0["term"].isin(TERMS + ["Post_avg", "pre_test"])][["outcome", "est", "fe", "term", "b", "se", "p", "N", "ntreat", "ncontrol", "status"]] if len(r0) else None
        var_b = pd.concat([E["A_rpchk"][E["A_rpchk"]["variant"].isin(["(b) rule", "(c) fixed effects"])], E["B_var"]]) if len(E["A_rpchk"]) else E["B_var"]
        put_df(new("14.4 Event study variants", "Numbers of the variant figures (V7-11)", "V7-11"), "Event-study variants (V7-11). Role: robustness.",
               [("Block 1, type (a): product cells, no prior-history rule (R0), by estimator (the stacked estimator on the same sample is in block 2, rule R0)", tab_a),
                ("Block 2, types (b) and (c): rules and fixed effects", var_b[var_b["term"].isin(TERMS + ["Avg02", "Avg12", "pre_test"]) | var_b["term"].str.endswith("_zero")][
                    ["level", "rule", "variant", "outcome", "fe", "clus", "term", "b", "se", "p", "N", "ntreat", "status"]] if len(var_b) else None),
                ("Block 2, type (d): by cohort, R+(g)", pd.concat([E["A_rpcohort"], E["B_rpcohort"]])[["level", "outcome", "term", "b", "se", "p", "N", "ntreat"]]
                 if len(E["A_rpcohort"]) else None)],
               "The figures are in docs/notes/figures_v7/variants (v7_ev_<level>_<outcome>_<type>).")
        for k in ("A_rpcohort", "B_rpcohort", "B_var"):
            longs += ev7_longs(E[k], "14.4 Event study variants", "V7-11", lambda r: "robustness")
        if len(r0):
            for _, r in r0[r0["term"].isin(TERMS + ["Post_avg", "pre_test"])].iterrows():
                longs.append({"Table": "14.4 Event study variants", "Panel": "N1, product cells; R0; type (a)", "Column": f"{name(r['outcome'])}, {r['est']}",
                              "Dependent variable": name(r["outcome"]), "Regressor": TLAB.get(r["term"], r["term"]), "Coefficient": r["b"], "Standard error": r["se"],
                              "p value": r["p"], "Stars": st(r["p"]), "Observations": r["N"], "Fixed effects": r["fe"], "Estimator": r["est"],
                              "Sample": "R0", "Request": "V7-11", "Role": "robustness", "FE code": r["fe"], "Block": "std (R0)"})
        # ---- 15.x regressions
        for step, sheet, what, req, cut, cl in (("c4", "15.1 Complexity, four digits", "Association by complexity at four digits (panels A to H)", "V7-05", "PCI4A_z, high_PCI, cx_mean, cx_t13, PCI4O_z, high_PCI4O, PCI6_z, PCI6_alt", "CL2 (variants CL2-hs6, CL2-d, p of CL-od)"),
                                                ("race4", "15.2 Race, four digits", "Horse race with PCI4A_z (K1), columns (10b) to (10e) (S5), leave one out", "V7-06, V6-25", "PCI4A_z, DIFF, FIELD, PROC, ubiq_z", "CL2 (variants CL2-hs6, CL2-d, p of CL-od)"),
                                                ("loc4", "15.3 Location, four digits", "Location by PCI4A_z and C1 to C3", "V7-07", "PCI4A_z, high_PCI, cx_mean, cx_t13", "CL-hs4"),
                                                ("cap", "15.5 Capital by stage", "Capital intensity by stage with two-way clustering and in the horse race", "V7-12", "high_* of 2.1, KLhi_s, KL_z, KL_t3", "CL2 (variants CL2-hs6, CL2-d, CL2-kl)"),
                                                ("dest", "16.2 Other destinations", "D and Dotros, total and by group", "V7-10", "type, rauch_bin_lib, high_PCI", "CL2")):
            rr = regs7(step)
            ws = new(sheet, what, req)
            put_rows(ws, V6W.render_regs(rr, f"{what} ({req})", info(req, "odpy cells (opy for location)", "FE3 to FE6, FL1 to FL3", cl,
                                                                   "primary in the rows marked K1; secondary S5; the rest as in the Role row")))
            put_desc(ws, desc7(step), {"leave_one_out": "Leave one out (FE4, CL2)", "cut_contents": "F. What each cut contains", "race_products": "Products in the common sample",
                                       "groups_2_2": "C. What is behind each group", "cells_N_by_group": "E. Cells with N >= 1 by group", "cap_same_partition": "Cuts with the same partition (estimated once)"})
            longs += longs_regs7(rr, sheet, cut)
        lad = regs7("ladder")
        ws = new("15.6 Fixed effects ladder", "Ladder L1 to L12 by trait and for the horse races (panels A to C)", "V7-13")
        put_desc(ws, {"C. Summary: last rung reached (sign of L4 kept with p < 0.10, CL2, and at least one quarter of the observations of L4)": ladder_summary(lad)})
        put_rows_after(ws, V6W.render_regs(lad, "Ladder of fixed effects (V7-13): panels A and B", info("V7-13", "common sample of V7-06 (PCI6_z: products with PCI6_z)",
                                                                                                        "L1 to L12 (Glossary)", "CL2 (variants CL2-hs6, CL2-d, p of CL-od)", "descriptive")))
        longs += longs_regs7(lad, "15.6 Fixed effects ladder")
        # ---- 15.4
        het7 = pd.concat([E["A_het7"], E["B_het7"]])
        hp7 = pd.concat([E["A_hetplc7"], E["B_hetplc7"]])
        sec, last = E["A_second"], E["A_last"]
        ws = new("15.4 Events by product group", "Heterogeneity by interaction in N1 and N6 (V7-08, V7-09 D, V7-12 G)", "V7-08")
        cols_ = ["level", "variant", "clus", "outcome", "group", "term", "b", "se", "p", "N", "ntreat", "status"]
        put_df_into(ws, [("Average effect by group (years 0 to 2; anyXL years 1 and 2), equality tests, pre-trend p by group, baseline means",
                          het7[het7["term"].isin(["Avg02", "Avg12", "p_equal_avg02", "p_equal_avg12", "p_equal_pre", "pre_test", "base_mean_treated"])][cols_] if len(het7) else None),
                         ("Placebo by group", hp7[hp7["term"].isin(["Avg02", "Avg12", "p_equal_avg02", "p_equal_avg12"])][cols_] if len(hp7) else None),
                         ("Event-time coefficients by group", het7[het7["term"].isin(TERMS)][cols_] if len(het7) else None),
                         ("Second MNE and last MNE leaves: interactions with high_PCI (C1) and FIELD (second tier)",
                          pd.concat([sec, last])[lambda z: z["variant"].isin(["high_PCI", "FIELD"]) & z["term"].isin(["Avg02", "Avg12", "p_equal_avg02", "pre_test"])][cols_] if len(sec) else None)])
        longs += ev7_longs(het7, "15.4 Events by product group", "V7-08", lambda r: "exploratory")
        longs += ev7_longs(hp7, "15.4 Events by product group", "V7-08", lambda r: "exploratory")
        # ---- 16.1
        dm, dfe, dg, dE, dpl = E["B_dmain"], E["B_dfe"], E["B_dgrp"], E["B_dE"], E["B_rpplc"]
        v6B = E["v6_B_fe"]
        v6refB = {y: tuple(r[["b", "se", "p"]]) for y in set(v6B["outcome"]) for r in [avg(v6B, y, variant="panel D, event (ii), all controls, EV6")] if r is not None} if len(v6B) else {}
        ws = new("16.1 Destination pattern", "Expansion event with R+(g): K4, S2, S4, demand shocks, which destinations, other forms, who", "V7-09")
        put_rows(ws, render_ev7(pd.concat([dm, dfe[dfe["variant"] == "main"]]), "Destination cells, expansion of the destinations of the MNE (V7-09): K4 = NEWL with EV6c",
                                info("V7-09", "aligned stacks, expansion event (ii) with all never-treated controls, R+(g)", "EV6, EV6c, EV6h", "CL-B",
                                     "primary in K4 (NEWL, EV6c); secondary S2 (EV6h); exploratory for the rest"), v6ref=v6refB, level="B"))
        rows_def = [("K4: NEWL, EV6c", dfe, "NEWL", "Avg02", {"variant": "main", "fe": "EV6c"}), ("S2: NEWL, EV6h", dfe, "NEWL", "Avg02", {"variant": "main", "fe": "EV6h"}),
                    ("NEWL, EV6", dm, "NEWL", "Avg02", {"variant": "main", "est": "ols"}), ("NEWL, EV6, CL2", dfe, "NEWL", "Avg02", {"variant": "cluster CL2 (od and HS4)", "fe": "EV6"}),
                    ("NEWL, EV6, CL2-d", dfe, "NEWL", "Avg02", {"variant": "cluster CL2-d (destination and HS4)", "fe": "EV6"}),
                    ("K4 with CL2", dfe, "NEWL", "Avg02", {"variant": "cluster CL2 (od and HS4)", "fe": "EV6c"}),
                    ("K4 with CL2-d", dfe, "NEWL", "Avg02", {"variant": "cluster CL2-d (destination and HS4)", "fe": "EV6c"}),
                    ("placebo, EV6", dpl, "NEWL", "Avg02", {"fe": "EV6"}), ("placebo, EV6c (criterion of K4)", dpl, "NEWL", "Avg02", {"fe": "EV6c"}),
                    ("PPML, NEWL", dm, "NEWL", "Avg02", {"variant": "PPML"}), ("PPML, NL", dm, "NL", "Avg02", {"variant": "PPML"}),
                    ("fixed composition", dE, "NEWL", "Avg02", {"variant": "fixed composition"}),
                    ("without products with hs_chg = 1, EV6", dE, "NEWL", "Avg02", {"variant": "without products with hs_chg = 1", "fe": "EV6"}),
                    ("without products with hs_chg = 1, EV6c", dE, "NEWL", "Avg02", {"variant": "without products with hs_chg = 1", "fe": "EV6c"})]
        rows_def += [(v, dE, "NEWL", "Avg02", {"variant": v}) for v in sorted(set(dE["variant"])) if v.startswith("without ") and len(v) <= 11] if len(dE) else []
        put_desc(ws, {"Robustness of K4 and other forms (V7-09 B and E), one row per variant": summary_table(dm, rows_def),
                      "Support of the fixed effects (treated cells with a control in the same destination x chapter / heading x year x stack)": U7.get("support_B"),
                      "C. Which destinations: average by destination group (dgroup) and by hi_d, lac_d; p of equality": dg[dg["term"].isin(["Avg02", "p_equal_avg02", "pre_test", "base_mean_treated"])][
                          ["fe", "variant", "outcome", "group", "term", "b", "se", "p", "N", "ntreat"]] if len(dg) else None,
                      "C. Entered cells by destination group": U7.get("dgroup_counts"),
                      "E. By cohort": dE[dE["term"].str.contains("_c20|AvgW")][["variant", "outcome", "term", "b", "se", "p", "N", "ntreat"]] if len(dE) else None,
                      "F. Who the new local exporters of the treated destination cells are (years 0 to 2) against the comparison cells": who_B(),
                      "D. Which products": "In 15.4 (level B rows)."})
        for k, lab in (("B_dmain", "main"), ("B_dfe", "fe"), ("B_dgrp", "dgrp"), ("B_dE", "dE"), ("B_rpplc", "placebo")):
            longs += ev7_longs(E[k], "16.1 Destination pattern", "V7-09",
                               lambda r: "primary" if (r["block"] == "dfe" and r["outcome"] == "NEWL" and r["fe"] == "EV6c" and r["variant"] == "main" and r["term"] == "Avg02")
                               else ("secondary" if ((r["block"] == "dfe" and r["outcome"] == "NEWL" and r["fe"] == "EV6h" and r["variant"] == "main") or
                                                     (r["block"] == "dgrp" and r["variant"] == "dgroup" and r["fe"] == "EV6c" and r["outcome"] == "NEWL")) else "exploratory"), "B")
        # ---- 17.1 and 17.2: linear trends (2026-12-01)
        T = E["T"]
        ws = new("17.1 Linear trends", "Event studies with a cell linear trend: key rows and the main blocks", "trend (2026-12-01)")
        put_desc(ws, {"Key rows without trend, with a full-window cell linear trend and with a pre-entry cell linear trend (averages; pre-trend p)": trend_summary(E),
                      "How the trends enter": pd.DataFrame([
                          {"Version": TRENDS["lt"], "What it does": "absorbs a slope of the year for every cell x stack (reghdfe / ppmlhdfe absorb cs#c.year). "
                           "Within a stack the event time is year - g, so a common trend of the entered cells is collinear with the event dummies: k = -4 is a "
                           "second reference year with k = -1 (no coefficient at -4; pre-trend test b-3 = b-2 = 0). The slopes use the years after entry too."},
                          {"Version": TRENDS["pt"], "What it does": "estimates the slope of every cell x stack on its untreated years only (comparison cells: "
                           "every year; entered cells: k <= -1; at least two years), extrapolates it and subtracts it from the outcome before the same event "
                           "study (the trend correction of Borusyak, Jaravel and Spiess). OLS only. Entered cells of the 2014 stack have two years before entry, "
                           "so their pre-entry coefficients are zero after the correction."}])})
        for (l, b), title in ((("A", "rpmain"), "Product cells, R+(g) and R(g) (K2, K3, T5, T6)"), (("B", "dmain"), "Destination cells, EV6"),
                              (("B", "dfe"), "Destination cells, EV6c and EV6h (K4, S2)")):
            for t in ("lt", "pt"):
                d = T.get((l, b, t), pd.DataFrame())
                if b == "dfe" and len(d):
                    d = d[d["variant"] == "main"]
                put_rows_after(ws, render_ev7(tlab(d, t), f"{title}: {TRENDS[t]}", [f"Block {b}, level {l}. Trend: {TRENDS[t]}."], level=l))
        ws = new("17.2 Trends, other blocks", "Every other event study of v7 with the full-window cell linear trend (and placebos with both)", "trend (2026-12-01)")
        for l, bl in TBLOCKS.items():
            for b in bl:
                if (l, b) in (("A", "rpmain"), ("B", "dmain"), ("B", "dfe")):
                    continue
                for t in ("lt", "pt"):
                    d = T.get((l, b, t), pd.DataFrame())
                    if not len(d):
                        continue
                    put_rows_after(ws, render_ev7(tlab(d, t), f"Level {l}, block {b}: {TRENDS[t]}", [f"Same sample and fixed effects as the block without trend."], level=l))
        for (l, b, t), d in T.items():
            if len(d):
                sheet = "17.1 Linear trends" if (l, b) in (("A", "rpmain"), ("B", "dmain"), ("B", "dfe")) else "17.2 Trends, other blocks"
                longs += ev7_longs(tlab(d, t).drop(columns=["trend"]), sheet, "trend (2026-12-01)", lambda r: "robustness", l)
        return longs
    return hook


def put_rows_after(ws, rows):
    r0 = ws.max_row + 2
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            ws.cell(row=r0 + i, column=j + 1, value=v)


def put_df_into(ws, frames):
    put_desc(ws, {k: v for k, v in frames})


# ---------------------------------------------------------------------------------------------------------------------
def main_results_v7(E, dec):
    """Main results of round v7 (HS 2007 base): the decision set in words, with the numbers."""
    d = {r[0]: r for r in dec}
    out = []
    for k, title in (("K1", "Complexity at four digits as an axis of its own"), ("K2", "New local exporters after entry, product cells, symmetric rule"),
                     ("K3", "No displacement of local exporters"), ("K4", "Destination pattern with destination demand shocks")):
        r = d.get(k)
        if r:
            num = f"Estimate {r[2]} (SE {r[3]}), interval {r[4]}, p {r[5]}. " if r[2] != "" else ""
            out.append((k, title, f"Met: {r[7]}. {num}{r[8]}", {"K1": "15.2", "K2": "14.1", "K3": "14.1", "K4": "16.1"}[k]))
    ts = trend_summary(E).set_index("Row")
    def _t(row, tag):
        if row not in ts.index or f"{tag}: estimate" not in ts or ts.loc[row, f"{tag}: estimate"] in ("", None) or pd.isna(ts.loc[row, f"{tag}: estimate"]):
            return "not estimated"
        return f"{ts.loc[row, f'{tag}: estimate']:+.3f} (p {ts.loc[row, f'{tag}: p']:.3f})"
    txt = "; ".join(f"{r.split(':')[0]} {_t(r, 'full-window trend')} with the full-window trend, {_t(r, 'pre-entry trend')} with the pre-entry trend"
                    for r in ("K2: NEWL, R+(g), years 0 to 2", "K3: anyXL, R+(g), years 1 and 2", "T5: NEWL, R(g), years 0 to 2", "K4: NEWL, destination cells, EV6c"))
    out.append(("Trends", "Event studies with a cell linear trend (robustness, not part of the decision set)", txt + ". Read the full-window trend: "
                "the pre-entry trend fails its own checks (pre-trend p < 0.001 for anyXL and NL; placebo of K4 +0.86, p 0.026), because the "
                "R+(g) rule fixes the pre-entry values of local exports and the extrapolated slope carries that selection. With the full-window "
                "trend K2 and K3 stay not met and K4 keeps its sign and grows but is met only at 10 percent; ln XL and NL on product cells vanish.", "17.1"))
    out.append(("Base", "Exports in HS 2007", "CHL, COL, CRI and SLV report HS 2012 codes in 2012-2016 and HS 2017 codes from 2017; URY mixes from 2016. Those codes "
                "were taken backward to HS 2007 (10.4 A). 699 agricultural HS 2007 products (860 in HS 2017).", "10.4"))
    return out


GLOSSARY_V7 = [
    ("Round v7 codes", ""),
    ("HS 2007 base", "Every product code is HS 2007: the codes of later revisions are taken backward with the UNSD conversion tables (10.4); classifications "
     "are taken to HS 2007 with one row per code before the merge."),
    ("R+(g)", "R(g) plus exports in g; required of the comparison cells (the entered cells meet it by definition). Under R+(g) anyXL in k = 0 is 1 in every cell."),
    ("PCI4A_z", "Atlas four-digit PCI (HS 1992, mean 2012-2018) by the heading of the HS 2007 code, standardized across agricultural products. Main index of the round."),
    ("PCI6_z, PCI6_alt, PCI4O_z, ubiq_z", "PCI6_z: OEC six-digit PCI in HS 2007, mean 2012-2018; PCI6_alt: the v6 index (HS 2017, 2018-2024) taken to HS 2007; "
     "PCI4O_z: OEC four-digit PCI in HS 2007; ubiq_z: ubiquity from BACI HS 2007, 2012-2018."),
    ("C1, C2, C3, high_PCI4O", "C1 high_PCI: PCI_p above the export weighted median; C2 cx_mean: above the simple mean; C3 cx_t13: export weighted terciles "
     "(High = 3, Low = 1, Middle = 2); high_PCI4O: PCI4_hs07 above its export weighted median."),
    ("hs_chg", "1 if the HS 2007 code has no one-to-one correspondence with HS 2012 or HS 2017 in the UNSD correlation tables."),
    ("NEWL_h, NEWL_inc, NEWL_newp", "NEWL_h: local firms new to the HS4 heading from the origin; NEWL_inc / NEWL_newp: new local exporters of a destination "
     "cell that did / did not already export the product to another destination."),
    ("EV6c, EV6h", "EV6 plus destination x HS chapter x year (EV6c) or destination x HS4 heading x year (EV6h), by stack."),
    ("Dhome, Dgrp, dgroup", "Destination group of the entrant MNE: (i) country of its parent; (ii) a destination the group already served from another of the "
     "nine origins before g; (iii) the rest."),
    ("KLhi_s, KL_z, KL_t3, stage_KL", "Capital intensity within the stage: above the stage ratio (US$112.9 and 118.2 thousand); log standardized within the "
     "stage; product terciles within the stage; stage x KLhi_s."),
    ("CL2-d, CL2-kl", "Two-way clusters: destination and HS4 heading; origin-destination pair and farm type or industry group."),
    ("L1 to L12", "Ladder of V7-13, all with the cell fixed effect: L1 year; L2 destination x year; L3 origin x year + destination x year; L4 origin x destination "
     "x year; L5 L4 + product x year; L6 L4 + pair x chapter x year; L7 L4 + pair x heading x year; L8 L4 + origin x heading x year + destination x heading "
     "x year; L9 L4 + origin x product x year; L10 L4 + destination x product x year; L11 L9 + L10; L12 L4 + cell-specific linear trend."),
    ("Block", "Column of All estimates with the block of the do-file or script that produced the row."),
    ("Role in v7", "primary: the exact row of K1 to K4; secondary: S1 to S5; diagnostic also labels the comparison of bases (10.4 D)."),
]

NOTES_V7 = [
    ("Round v7: base", "Exports in HS 2007 (wp_agro_v7_hs07.py): check by origin and year with the UNSD tables HS 2017 x HS 2007, HS 2017 x HS 2012 (data/raw/unsd) "
     "and HS 2012 x HS 2007 (UNSD, 'HS 2012 to HS 2007 Correlation and conversion tables', downloaded 2026-11-30). Later codes taken backward with the conversion "
     "sheets; no code converted forward; the Uruguay 2016-2018 shifted codes are corrected first."),
    ("Round v7: downloads", "OEC public API (2026-11-30): complexity_pci_a_hs07_hs6 and _hs07_hs4 (PCI HS 2007, 2008-2024; 2012-2018 used), trade_i_baci_a_07 "
     "(BACI HS 2007, 2012-2018, agricultural sections and totals by exporter) for ubiquity. The USDA FAS BICO list could not be obtained: fas.usda.gov refuses "
     "automated downloads and the GATS product-group page lists the groups and commodity names, not the HS codes; V6-25 (BICO), column (13) of 15.2 and S1 "
     "are not estimated."),
    ("Round v7: corrections (V7-01)", "1 Product classifications in HS 2007 with every column; 2 anyXL pre-trend test b-3 = 0; 3 NEWL_fw without the 2014 cohort; "
     "4 first stage of D with k = 0 by cohort and group; 5 R3 row of anyXL estimated (see 12.2); 6 baseline means in 12.5; 7 and 8 counts in 10.2; 9 P1, P4 "
     "and P5 by group in 12.4; 10 panel F of 11.1 replaced; 11 answer 10 of 10.1 replaced by the table of 10.4; 12 singletons stored, identifying cells of "
     "EV6 and EV7 counted with a control in their group, Sun and Abraham average over the coefficients that exist; 13 column Block and labels of placebo, "
     "destination and EV3 rows."),
    ("Round v7: inference (V6-31)", "Wild cluster bootstrap: unrestricted, Rademacher weights by product cell, 999 draws, on the demeaned data (FE cell x stack "
     "and origin x year x stack). Randomization: 1,000 permutations of the treated status within stack x origin x type of production."),
    ("Round v7: linear trends (17.1, 17.2)", "Added 2026-12-01: every event study of v7 re-estimated with a cell x stack linear trend over the full window "
     "(absorb cs#c.year; reference years -1 and -4) and the main blocks also with a pre-entry trend (slope on the untreated years, extrapolated and "
     "subtracted; OLS only). Under a trend the product-cell block also runs R(g) (T5, T6). wp_agro_v7_event.do, third argument lt or pt."),
    ("Round v7: ladder L12", "Cell fixed effect and cell-specific linear trend with origin x destination x year, estimated by alternating projections; cells "
     "with fewer than three years dropped; two-way clustered sandwich."),
]


def main() -> None:
    figures = "--no-figures" not in sys.argv
    # inherited parts: the v5 and v6 builders on the HS 2007 base
    ANS.ANSWERS = [list(a) for a in ANS.ANSWERS]
    if len(ANS.ANSWERS) >= 10:
        ANS.ANSWERS[9][2] = "Replaced in v7 (V7-01 point 11) by the table of the check of the revision by origin and year in 10.4 (panel A)."
    V6W.FIG6 = FIG7 / "inherited_v6"
    B.FIG = FIG7 / "inherited_v5"
    B.FIGCACHE = OUT7 / "v5_figure_tables_hs07.pkl"
    B.CLASSES = V6 / "classes_v6.parquet"
    B.CLASSES_TITLE = "Product classifications: one row per HS 2007 agricultural product (all columns of v5, v6 and v7)"
    B.CLASSES_DESC = [("PCI6_hs07, PCI4_hs07, ubiq_hs07, PCI6_alt", "OEC PCI HS 2007 six and four digits (2012-2018), ubiquity from BACI HS 2007, and the v6 index taken to HS 2007"),
                      ("PCI4A_z, PCI4O_z, cx_mean, cx_t13, high_PCI4O", "Complexity columns of round v7 (Glossary)"),
                      ("KLhi_s, KL_z, KL_t3, stage_KL, hs_chg", "Capital intensity within the stage and HS changes (Glossary); hs_n1 is an alias of hs_chg")]
    evs = {f"{l}_{b}": V6W.ev(l, b) for l in ("A", "B") for b in ("main", "cohort", "placebo", "chk", "fe", "het", "hetplc", "bridge")}
    v5A, v5B = V6W.v5_number("A"), V6W.v5_number("B")
    e5 = B.load_events()
    x = e5[(e5["cellset"] == "B") & (e5["block"] == "fe") & (e5["est"] == "twfe") & (e5["fe"] == "EV3") & (e5["term"] == "Post_avg") & (e5["sample"] == "g_ps")] if len(e5) else e5
    state = {"evs": evs, "v5A": v5A, "v5B": v5B, "v5Bstk": {r["outcome"]: r["b"] for _, r in x.iterrows()} if len(x) else {}}
    E = {f"{l}_{b}": ev7(l, b) for l, bl in (("A", ("rpmain", "rpcohort", "rpchk", "rpplc", "newlh", "het7", "hetplc7", "ring", "decomp", "second", "last")),
                                             ("B", ("dmain", "dfe", "dgrp", "dE", "rpplc", "rpcohort", "het7", "hetplc7", "var"))) for b in bl}
    f0 = OUT7 / "ev5_A_std_g_r0.dta"
    E["A_r0std"] = pd.read_stata(f0) if f0.exists() else pd.DataFrame()
    E["U7"] = pickle.load(open(V7 / "ev7_universe.pkl", "rb"))
    E["T"] = {(l, b, t): ev7t(l, b, t) for l, bl in TBLOCKS.items() for b in bl for t in ("lt", "pt") if t == "lt" or b in PTBLOCKS[l]}
    for k in ("A_main", "B_fe", "A_het", "B_het"):
        E[f"v6_{k}"] = evs[k]
    figdata, index = [], []
    if figures:
        if V6W.FIG6.exists():
            shutil.rmtree(V6W.FIG6)  # generated figures only; v6_fig* are redrawn just below
        V6W.figures(evs, e5, V6W.desc("race").get("leave_one_out"), figdata, index)
        B.FIG = FIG7 / "inherited_v5"  # V6W.figures points B.FIG at inherited_v6; the v5 figures drawn by B.main go to their own folder
        figures_v7(E, figdata, index)
        sheets_ev = [("12.1", evs["A_main"]), ("12.1b cohort", evs["A_cohort"]), ("12.1b placebo", evs["A_placebo"]), ("12.2", evs["A_chk"]),
                     ("12.3", evs["B_main"]), ("12.3 panels B-D", evs["B_fe"]), ("12.3b cohort", evs["B_cohort"]), ("12.3b placebo", evs["B_placebo"]),
                     ("12.5 A", evs["A_het"]), ("12.5 B", evs["B_het"]), ("12.5 placebo", pd.concat([evs["A_hetplc"], evs["B_hetplc"]])),
                     ("13.1", E["A_ring"]), ("13.2", E["A_decomp"]), ("13.3", E["A_second"]), ("13.12", E["A_last"]), ("14.1", E["A_rpmain"]),
                     ("14.1 robustness", E["A_rpchk"]), ("14.1 placebo", E["A_rpplc"]), ("14.2", E["A_newlh"]), ("15.4 A", E["A_het7"]), ("15.4 B", E["B_het7"]),
                     ("15.4 placebo", pd.concat([E["A_hetplc7"], E["B_hetplc7"]])), ("16.1", E["B_dmain"]), ("16.1 fixed effects", E["B_dfe"]),
                     ("16.1 destinations", E["B_dgrp"]), ("16.1 other forms", E["B_dE"]), ("16.1 placebo", E["B_rpplc"])]
        figures_all([(s, d.drop(columns=[c for c in ("level",) if c in d]) if len(d) else d) for s, d in sheets_ev], figdata, index)
        figures_trend(E, figdata, index)
    hook6 = V6W.build_hook(state)
    btB = V6W.bridge_table("B", evs["B_bridge"], evs["B_main"], V6W.regs("bridge"), state["v5Bstk"])
    btA = V6W.bridge_table("A", evs["A_bridge"], evs["A_main"], V6W.regs("bridge"), {})
    state["dg"] = V6W.dg_verdict(pd.concat([btB, btA]))
    dec = decision_rows(E)
    prim = V6W.primary_rows(state)
    hdr = ("Test", "Exact row", "Estimate", "SE", "95 percent interval", "p", "Criterion", "Met", "Notes")
    B.PRIMARY = ("Decision set of round v7 (fixed before running, Part E): four tests and five secondaries, HS 2007 base", hdr,
                 dec + [("",), (prim[0] + ", estimated on the HS 2007 base (the comparison with the HS 2017 base is in 10.4 D)",), prim[1]] + prim[2])
    B.MAIN_TITLE = "Main results of round v7 (HS 2007 base)"
    B.MAIN_RESULTS = main_results_v7(E, dec)
    B.GLOSSARY = B.GLOSSARY + V6W.GLOSSARY_V6 + GLOSSARY_V7
    B.NOTES = B.NOTES + V6W.NOTES_V6 + NOTES_V7
    B.READ_TITLE = "Multinationals and agricultural exports: all estimates, round v7 (HS 2007 base), November 2026"
    B.READ_EXTRA = [("Round v7", "Every sheet is estimated on the HS 2007 base (10.4). Sheets 10.4, 13.1 to 13.12, 14.1 to 14.4, 15.1 to 15.6, 16.1, 16.2, 17.1 and 17.2 "
                     "(event studies with a cell linear trend, added 2026-12-01) are new. The Decision set at the top of Main results was fixed before running. All estimates has the column Block. Figures: "
                     "docs/notes/figures_v7 (v7_fig*, variants/, all_event_studies/, inherited_v5/, inherited_v6/).")]
    B.LONG_EXTRA_COLS = ["Request", "Role", "FE code", "Cut variable", "Group", "Block"]
    B.FIG_EXTRA = ([], figdata, index)
    B.HOOK_SHEETS = build_hook7(E, state, hook6)
    B.XLSX = XLSX7
    sys.argv = [sys.argv[0]] + (["--no-figures"] if not figures else [])
    B.main()


# patches of the inherited builders (V7-01 points 12 and 13)
_ev_longs6 = V6W.ev_longs


def _ev_longs_v7(d, sheet, request, role_fn, level):
    out = _ev_longs6(d, sheet, request, role_fn, level)
    if not len(d):
        return out
    keep = d["term"].isin(TERMS + ["Avg02", "Avg04", "pre_test"]) | d["term"].str.contains("_c20|AvgW|Avg02_c|p_equal", regex=True)
    rows = d[keep].reset_index(drop=True)
    for o, (_, r) in zip(out, rows.iterrows()):
        lev = r.get("level", level) if "level" in r else level
        o["Block"] = r["block"]
        plc = r["block"] in ("placebo", "hetplc")
        o["Panel"] = f"{V6W.LEV.get(lev, lev)}; {'placebo at g - 3; ' if plc else ''}{r['variant']}; {r['group']}"
        o["Fixed effects"] = evfe(lev, r["fe"]) if r["fe"] != "FE4=EV3" else "FE4 = EV3"
        if sheet.startswith("12.2") and r["fe"] == "EV3":
            o["Fixed effects"] = "EV3: cell + origin x year + type of production x year (by stack)"
    return out


V6W.ev_longs = _ev_longs_v7
_longs_regs6 = V6W.longs_from_regs


def _longs_regs_v7(recs, sheet, cut=""):
    out = _longs_regs6(recs, sheet, cut)
    sing = {(r["panel"], str(r["col"]), r["dep"]): r.get("singletons") for r in recs}
    for o in out:
        o["Singletons dropped"] = sing.get((o["Panel"], o["Column"], o["Dependent variable"]))
        o.setdefault("Block", "regression")
    return out


V6W.longs_from_regs = _longs_regs_v7


if __name__ == "__main__":
    main()
