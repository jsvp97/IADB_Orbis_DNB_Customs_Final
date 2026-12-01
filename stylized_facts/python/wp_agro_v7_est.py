"""
wp_agro_v7_est.py  --  regressions of round v7 (especificaciones_estimaciones_v7_2026-11-30), HS 2007 base
==========================================================================================================

    WP_HS07=1 WP_YEARS=2012-2018 WP_SCOPES=agro python wp_agro_v7_est.py [step ...]

Steps and sheets:
  c4       V7-05, 15.1  association by complexity at four digits (PCI4A_z; cuts C1 high_PCI, C2 cx_mean, C3 cx_t13; PCI4O_z,
                        high_PCI4O; weighted; six digits with the corrected PCI6_z and with PCI6_alt), panel F described
  race4    V7-06, 15.2  horse race with PCI4A_z (K1), columns (10b) to (10e) (S5), cluster variants, leave-one-out; V6-25
                        column (13) is not estimable (no BICO list, see Technical notes)
  loc4     V7-07, 15.3  location by PCI4A_z and C1 to C3 (cluster CL-hs4)
  cap      V7-12, 15.5  capital intensity by stage: the partitions of 2.1 with CL2 (+ CL2-hs6, CL2-d, CL2-kl), gradient,
                        2.2 with CL2, horse race by stage, both presence measures, location by stage
  ladder   V7-13, 15.6  ladder of fixed effects L1 to L12 by trait and for the horse races (L12 = cell-specific linear trend,
                        estimated by alternating projections and a two-way clustered sandwich)
  dest     V7-10, 16.2  D and Dotros, total and by group
  tier2    V6-22, 23, 24, 25 (processing_degree_v2), 26, 27, 29 (sheets 13.4 to 13.11) with the adjustments of Part D
  basecmp  V7-00 D      T1 to T4 with PCI6_alt (the v6 index taken to HS 2007) on the HS 2007 base
  infer    V6-31        wild cluster bootstrap (CL-op, Rademacher, 999) and randomization p (1,000 permutations of Treat
                        within origin x type, inside each stack) for NEWL, average 0 to 2, R(g) and R+(g)
Cluster codes (Part A): CL2 = od + HS4; CL2-hs6 = od + HS6; CL2-d (new) = destination + HS4; CL-od; CL2-kl (new) = od +
farm type or industry group. Output: output/wp_2012_2018_hs07/agro/v7/v7_regs_<step>.pkl and v7_desc_<step>.pkl
"""
from __future__ import annotations

import gc
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

os.environ["WP_HS07"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wp_common as W  # noqa: E402
import wp_agro_v6_est as E  # noqa: E402   (fit, groups_interact, loaders; REGS and DESC live there)
import pyfixest as pf  # noqa: E402
from pyfixest.estimation import demean  # noqa: E402
from scipy.stats import norm  # noqa: E402

assert W.HS07 and W.YEAR_WINDOW == (2012, 2018)
V4, V6, V7 = W.WP_INT / "v4", W.WP_INT / "v6", W.WP_INT / "v7"
OUT = W.WP_OUT / "agro" / "v7"
E.CL.update({"CL2-d": "destc+hs4", "CL2-kl": "od+srcg", "CL-oh": "ohs4"})
E.FE.update({})
VAR3 = ("CL2-hs6", "CL2-d", "CL-od")            # the variants reported next to CL2 in the regressions
DEPS = E.DEPS
fit = E.fit
LADDER = {"L1": "odp + year", "L2": "odp + dy", "L3": "odp + oy + dy", "L4": "odp + ody", "L5": "odp + ody + py",
          "L6": "odp + ody + odh2y", "L7": "odp + ody + odh4y", "L8": "odp + ody + oh4y + dh4y", "L9": "odp + ody + opy",
          "L10": "odp + ody + dpy", "L11": "odp + ody + opy + dpy", "L12": "TREND"}


# ---------------------------------------------------------------------------------------------------------------------
def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    od, op = E.load_od(), E.load_op()
    y = od["year"].astype(str)
    od["destc"] = od["country_dest"]
    od["hs2"] = od["hs"].str[:2]
    od["hs4"] = od["hs"].str[:4]
    od["dy"] = od["country_dest"] + "_" + y
    od["oy"] = od["country_orig"] + "_" + y
    od["py"] = od["hs"] + "_" + y
    od["odh2y"] = od["od"] + "_" + od["hs2"] + "_" + y
    od["odh4y"] = od["od"] + "_" + od["hs4"] + "_" + y
    od["oh4y"] = od["country_orig"] + "_" + od["hs4"] + "_" + y
    od["dh4y"] = od["country_dest"] + "_" + od["hs4"] + "_" + y
    od["srcg"] = od["src_id"].fillna(-1).astype(int).astype(str)
    od["FIELD"] = (od["type"] == "Field crops").astype(float)
    od["PROC"] = (od["stage"] == "Processing").astype(float)
    od["DIFF"] = np.where(od["rauch_bin_con"].isin(["Differentiated", "Not differentiated"]),
                          (od["rauch_bin_con"] == "Differentiated").astype(float), np.nan)
    od["DIFFL"] = np.where(od["rauch_bin_lib"].isin(["Differentiated", "Not differentiated"]),
                           (od["rauch_bin_lib"] == "Differentiated").astype(float), np.nan)
    od["HIC1"] = np.where(od["high_PCI"].isin(["High", "Low"]), (od["high_PCI"] == "High").astype(float), np.nan)
    op["hs4"] = op["hs"].str[:4]
    op["FIELD"] = (op["type"] == "Field crops").astype(float)
    return od, op


def asoc_cont(od, trait, sheet, panel, req, role_fn, fes=("FE3", "FE4", "FE5", "FE6"), alt=VAR3, label=None, sample=""):
    """Full ASOC, continuous form: ln X and ln XL on R and R x trait, R in {ln N, D}."""
    for reg in ("lnN", "D"):
        for dep in DEPS:
            d = E.asoc_sample(od, reg, dep)
            d = d[d[trait].notna()].copy()
            d["RxT"] = d[reg] * d[trait]
            for fe in fes:
                role, tag = role_fn(reg, dep, fe)
                fit(d, dep, [reg, "RxT"], fe, sheet, f"{panel}: {DEPS[dep]} on {reg} and {reg} x {label or trait}", fe, req, role,
                    alt_cl=alt, sample=(sample + ("; " + tag if tag else "")).strip("; "))
            del d
            gc.collect()


def asoc_groups(od, col, sheet, panel, req, role="exploratory", fes=("FE3", "FE4", "FE5", "FE6"), pairs=(("High", "Low"),), alt=(),
                regs=("lnN", "D"), sample_filter=None):
    for reg in regs:
        for dep in DEPS:
            d = E.asoc_sample(od, reg, dep)
            if sample_filter is not None:
                d = d[sample_filter(d)].copy()
            d[col] = d[col].fillna("Not classified")
            g = dict(E.groups_interact(d, reg, col, reg + "G"))
            tests = [(f"{a} = {b}", g.get(a), g.get(b)) for a, b in pairs]
            for fe in fes:
                fit(d, dep, list(g.values()), fe, sheet, f"{panel}: {DEPS[dep]} on {reg} x {col}", fe, req, role, tests=tests, alt_cl=alt)
            del d
            gc.collect()


def describe_cut(cls, col):
    V = cls["v_1218"].sum()
    rows = []
    for g, y in cls.groupby(col):
        vy = y["v_1218"].sum()
        r = {"Cut": col, "Group": g, "Products": len(y), "Share of exports 2012-2018 (%)": 100 * vy / V}
        for c in ("type", "stage", "rauch_bin_lib"):
            for k, z in y.groupby(c):
                r[f"{c}: {k}, % of group exports"] = 100 * z["v_1218"].sum() / max(vy, 1)
        rows.append(r)
    return rows


# ---------------------------------------------------------------------------------------------------------------------
def step_c4(od, op):
    req = "V7-05"
    asoc_cont(od, "PCI4A_z", "15.1", "A. Continuous", req, lambda r, d, f: ("exploratory", ""), label="PCI4A_z")
    for col, pan in (("high_PCI", "B. C1 weighted median"), ("cx_mean", "C. C2 simple mean"), ("cx_t13", "D. C3 extreme terciles")):
        asoc_groups(od, col, "15.1", pan, req)
    for dep in DEPS:
        d = E.asoc_sample(od, "lnN", dep)
        c = d[d["PCI4O_z"].notna()].copy()
        c["RxT"] = c["lnN"] * c["PCI4O_z"]
        for fe in ("FE4", "FE6"):
            fit(c, dep, ["lnN", "RxT"], fe, "15.1", f"E. Another source: {DEPS[dep]} on ln N and ln N x PCI4O_z", fe, req, "exploratory")
    asoc_groups(od, "high_PCI4O", "15.1", "E. Another source, groups", req, fes=("FE4", "FE6"), regs=("lnN",))
    # G. weighted
    for dep in DEPS:
        d = od[(od["N"] >= 1) & od[dep].notna() & od["PCI4A_z"].notna()].copy()
        d["RxT"] = d["lnN"] * d["PCI4A_z"]
        fit(d, dep, ["lnN", "RxT"], "FE4", "15.1", f"G. Weighted by the average exports of the odp cell: {DEPS[dep]} on ln N and ln N x PCI4A_z",
            "FE4", req, "descriptive", w="wodp")
    # H. six digits, corrected index and the v6 index taken to HS 2007
    asoc_cont(od, "PCI6_z", "15.1", "H. Six digits, PCI6_z (OEC HS 2007, 2012-2018)", req, lambda r, d, f: ("exploratory", ""), alt=())
    for dep in DEPS:
        d = E.asoc_sample(od, "lnN", dep)
        c = d[d["PCI6_alt_z"].notna()].copy()
        c["RxT"] = c["lnN"] * c["PCI6_alt_z"]
        for fe in ("FE4", "FE6"):
            fit(c, dep, ["lnN", "RxT"], fe, "15.1", f"H. Six digits, PCI6_alt (v6 index in HS 2007): {DEPS[dep]} on ln N and ln N x PCI6_alt",
                fe, req, "exploratory")
    cls = pd.read_parquet(V6 / "classes_v6.parquet")
    rows = []
    for col in ("high_PCI", "cx_mean", "cx_t13", "high_PCI4O"):
        rows += describe_cut(cls, col)
    E.DESC["cut_contents"] = pd.DataFrame(rows)
    E.DESC["cut_cross"] = {f"{a} x {b}": pd.crosstab(cls[a], cls[b]).reset_index() for a, b in
                           (("high_PCI", "cx_mean"), ("high_PCI", "cx_t13"), ("high_PCI", "high_PCI4O"), ("cx_mean", "cx_t13"),
                            ("cx_mean", "high_PCI4O"), ("cx_t13", "high_PCI4O"))}


def race_base(od, reg, dep, extra=()):
    need = ["PCI4A_z", "DIFF", "ubiq_z"] + list(extra)
    if reg == "lnN":
        d = od[(od["N"] >= 1) & od[dep].notna()]
    else:
        d = od[od[dep].notna()]
    d = d[d["stage"].isin(["Farm", "Processing"])]
    for c in need:
        d = d[d[c].notna()]
    return d.copy()


def step_race4(od):
    req = "V7-06"
    origins = sorted(od["country_orig"].unique())
    cols = {"(1)": ["PCI4A_z"], "(2)": ["DIFF"], "(3)": ["FIELD"], "(4)": ["PROC"], "(5)": ["ubiq_z"], "(6)": ["PCI4A_z", "DIFF"],
            "(7)": ["PCI4A_z", "FIELD"], "(8)": ["PCI4A_z", "PROC"], "(9)": ["PCI4A_z", "ubiq_z"], "(10)": ["PCI4A_z", "DIFF", "FIELD", "PROC"],
            "(11)": ["PCI4A_z", "DIFF", "FIELD", "PROC", "ubiq_z"], "(12)": ["PCI4A_z", "DIFF", "FIELD", "PROC"] + [f"o_{o}" for o in origins[1:]],
            "(10b)": ["PCI4A_z", "DIFFL", "FIELD", "PROC"], "(10c)": ["HIC1", "DIFF", "FIELD", "PROC"], "(10d)": ["PCI4O_z", "DIFF", "FIELD", "PROC"],
            "(10e)": ["PCI6_z", "DIFF", "FIELD", "PROC"]}
    npr = {}
    for reg, deps in (("lnN", ["lnX", "lnXL"]), ("D", ["lnXL"])):
        for dep in deps:
            d = race_base(od, reg, dep)
            for o in origins[1:]:
                d[f"o_{o}"] = (d["country_orig"] == o).astype(float)
            npr[f"{reg} {dep}"] = int(d["hs"].nunique())
            d6 = d[d["PCI6_z"].notna()]
            for k, terms in cols.items():
                x = d6 if k == "(10e)" else d
                x = x[x[[t for t in terms]].notna().all(axis=1)].copy()
                for t in terms:
                    x[f"{reg}x{t}"] = x[reg] * x[t]
                regs = [reg] + [f"{reg}x{t}" for t in terms]
                for fe in ("FE4", "FE6"):
                    prim = reg == "lnN" and k == "(10)" and fe == "FE4"
                    sec = reg == "lnN" and k == "(10e)" and fe == "FE4"
                    role = "primary" if prim else ("secondary" if sec else "robustness")
                    tag = "K1" if prim else ("S5" if sec else "")
                    smp = "common sample of column (11) with PCI4A_z" + ("; products with PCI6_z" if k == "(10e)" else "")
                    fit(x, dep, regs, fe, "15.2", f"{DEPS[dep]} on {reg} and {reg} x traits, column {k}", f"{k} {fe}", req, role, alt_cl=VAR3,
                        sample=(smp + ("; " + tag if tag else "")))
            # K1 repeated in the sample of products with PCI6_z (robustness)
            if reg == "lnN":
                x = d6.copy()
                for t in cols["(10)"]:
                    x[f"{reg}x{t}"] = x[reg] * x[t]
                for fe in ("FE4", "FE6"):
                    fit(x, dep, [reg] + [f"{reg}x{t}" for t in cols["(10)"]], fe, "15.2",
                        f"{DEPS[dep]} on {reg} and {reg} x traits, column (10) in the sample of products with PCI6_z", f"(10) {fe}", req,
                        "robustness", alt_cl=VAR3, sample="products with PCI6_z")
            del d, d6
            gc.collect()
    E.DESC["race_products"] = pd.DataFrame([{"Sample": k, "Products": v} for k, v in npr.items()])
    E.DESC["col13"] = "Column (13) of V6-25 (ln N x 1[bico = Bulk]) and S1 are not estimable: the USDA FAS BICO list could not be obtained."
    # leave-one-out
    top = od.groupby("hs")["X"].sum().sort_values(ascending=False).head(10).index.tolist()
    rows = []
    for dep in DEPS:
        d = E.asoc_sample(od, "lnN", dep)
        d = d[d["PCI4A_z"].notna()].copy()
        d["RxT"] = d["lnN"] * d["PCI4A_z"]
        for kind, vals, colname in (("product", top, "hs"), ("origin", sorted(d["country_orig"].unique()), "country_orig")):
            for v in vals:
                r = fit(d[d[colname] != v], dep, ["lnN", "RxT"], "FE4", "15.2", f"Leave one out: {DEPS[dep]}, without {kind} {v}", "FE4", req, "robustness")
                c = r["cells"].get("RxT", (np.nan,) * 3)
                rows.append({"Dependent variable": DEPS[dep], "Excluded": f"{kind} {v}", "Coefficient of ln N x PCI4A_z": c[0], "SE (CL2)": c[1],
                             "p": c[2], "N": r["n"]})
    E.DESC["leave_one_out"] = pd.DataFrame(rows)


def loc_v7(o, regs, sheet, label, req, role="exploratory", cl="CL-hs4"):
    for dep, sub in (("D", o), ("lnN", o[o["N"] >= 1]), ("S", o)):
        for fk in E.FL:
            fit(sub, dep, regs, fk, sheet, f"{label}: {dep}", fk, req, role, cl=cl, sample="opy cells with X > 0")
            fit(sub, dep, regs, fk, sheet, f"{label}, weighted by X_opy: {dep}", fk, req, "robustness", cl=cl, w="X")
    for fk in E.FL:
        fit(o[o["N"] >= 1], "S", regs, fk, sheet, f"{label}, conditional on N >= 1: S", fk, req, "robustness", cl=cl)


def step_loc4(op):
    req = "V7-07"
    loc_v7(op[op["PCI4A_z"].notna()].copy(), ["PCI4A_z"], "15.3", "Location on PCI4A_z", req)
    for col in ("high_PCI", "cx_mean", "cx_t13"):
        o = op.copy()
        o[col] = o[col].fillna("Not classified")
        regs = []
        for g in sorted(o[col].unique()):
            if g in ("Low",):
                continue
            v = f"g_{''.join(ch for ch in g if ch.isalnum())}"
            o[v] = (o[col] == g).astype(float)
            regs.append(v)
        loc_v7(o, regs, "15.3", f"Location on {col} (Low omitted)", req)


# ---------------------------------------------------------------------------------------------------------------------
CUTS21 = {"Farm": ["high_gap30", "high_gap55", "high_umed", "high_gap90", "high_up75", "high_agg", "high_wmed", "high_gap150", "high_wp75"],
          "Processing": ["high_gap70", "high_gap100", "high_agg", "high_umed", "high_gap130", "high_up75", "high_gap150", "high_wmed",
                         "high_gap240", "high_wp75"]}
ALT21 = {"Farm": ["high_alt_assets_pw", "high_alt_mach_per_acre", "high_alt_mach_per_sales"], "Processing": ["high_alt_cap_pw", "high_alt_cap_per_va"]}


def step_cap(od, op):
    req = "V7-12"
    cls = pd.read_parquet(V6 / "classes_v6.parquet")
    seen = {}
    for st in ("Farm", "Processing"):
        for col in CUTS21[st] + ALT21[st]:
            if col not in od:
                continue
            sub = od[od["stage"] == st]
            part = tuple(sorted(cls.loc[(cls["stage"] == st) & (cls[col] == "High"), "hs"]))
            if (st, part) in seen:                       # the same partition as another cut: estimated once
                E.DESC.setdefault("cap_same_partition", []).append({"Stage": st, "Cut": col, "Same partition as": seen[(st, part)]})
                continue
            seen[(st, part)] = col
            asoc_groups(sub, col, "15.5", f"A. {st} stage, {col}", req, pairs=(("High", "Low"),), alt=("CL2-hs6", "CL2-d", "CL2-kl", "CL-od"))
    # B. gradient
    for st in ("Farm", "Processing"):
        sub = od[(od["stage"] == st) & od["KL_z"].notna()]
        for reg in ("lnN", "D"):
            for dep in DEPS:
                d = E.asoc_sample(sub, reg, dep).copy()
                d["RxKL"] = d[reg] * d["KL_z"]
                for fe in ("FE4", "FE6"):
                    fit(d, dep, [reg, "RxKL"], fe, "15.5", f"B. {st} stage, gradient: {DEPS[dep]} on {reg} and {reg} x KL_z", fe, req, "exploratory",
                        alt_cl=("CL2-hs6", "CL2-d", "CL2-kl"))
        asoc_groups(sub, "KL_t3", "15.5", f"B. {st} stage, terciles", req, fes=("FE4", "FE6"),
                    pairs=(("T1 (low)", "T2"), ("T1 (low)", "T3 (high)"), ("T2", "T3 (high)")))
    # C. 2.2 with CL2: one coefficient per farm type or industry group with at least 1 percent of the exports of its stage
    keep = []
    for st in ("Farm", "Processing"):
        c = cls[cls["stage"] == st]
        sh = c.groupby("src_id")["v_1218"].sum() / c["v_1218"].sum()
        keep += list(sh[sh >= 0.01].index)
    for st in ("Farm", "Processing"):
        for dep in DEPS:
            d = E.asoc_sample(od[(od["stage"] == st) & od["src_id"].isin(keep)], "lnN", dep).copy()
            d["grp22"] = d["src_id"].astype(int).astype(str) + " " + d["src_label"].fillna("").astype(str).str[:30]
            g = dict(E.groups_interact(d, "lnN", "grp22", "lnNg"))
            fit(d, dep, list(g.values()), "FE4", "15.5", f"C. {st} stage, one coefficient per group (>= 1% of the stage): {DEPS[dep]} on ln N x group",
                "FE4", req, "exploratory")
    rows = []
    for (st, sid), y in cls[cls["src_id"].isin(keep)].groupby(["stage", "src_id"]):
        V = cls.loc[cls["stage"] == st, "v_1218"].sum()
        r = {"Stage": st, "Group": int(sid), "Label": y["src_label"].iloc[0], "Products": len(y), "Share of the stage's exports (%)": 100 * y["v_1218"].sum() / V,
             "Capital per worker (US$ thousand)": y["kl"].iloc[0]}
        for k, z in y.groupby("type"):
            r[f"type: {k}, % of group exports"] = 100 * z["v_1218"].sum() / y["v_1218"].sum()
        rows.append(r)
    E.DESC["groups_2_2"] = pd.DataFrame(rows)
    # D. horse race by stage
    for st in ("Farm", "Processing"):
        for reg, deps in (("lnN", ["lnX", "lnXL"]), ("D", ["lnXL"])):
            for dep in deps:
                d = race_base(od, reg, dep, extra=("KLhi_s",))
                d = d[d["stage"] == st]
                for lab, terms in (("column (10) without PROC, plus KLhi_s", ["PCI4A_z", "DIFF", "FIELD", "KLhi_s"]),
                                   ("the same without FIELD", ["PCI4A_z", "DIFF", "KLhi_s"])):
                    x = d.copy()
                    for t in terms:
                        x[f"{reg}x{t}"] = x[reg] * x[t]
                    for fe in ("FE4", "FE6"):
                        fit(x, dep, [reg] + [f"{reg}x{t}" for t in terms], fe, "15.5", f"D. {st} stage, horse race, {lab}: {DEPS[dep]} on {reg}",
                            fe, req, "exploratory", alt_cl=("CL2-hs6", "CL2-d", "CL2-kl"))
    # E. cells with N >= 1 by group (the two measures of presence side by side are in panel A)
    rows = []
    for st in ("Farm", "Processing"):
        for col in ("high_agg",):
            for g, y in od[od["stage"] == st].groupby(col):
                rows.append({"Stage": st, "Cut": col, "Group": g, "odpy cells with X > 0": len(y), "with N >= 1": int((y["N"] >= 1).sum())})
    E.DESC["cells_N_by_group"] = pd.DataFrame(rows)
    # F. location by stage
    for st in ("Farm", "Processing"):
        o = op[(op["stage"] == st) & op["KLhi_s"].notna()].copy()
        loc_v7(o, ["KLhi_s"], "15.5", f"F. {st} stage, location on KLhi_s", req)
    if "cap_same_partition" in E.DESC:
        E.DESC["cap_same_partition"] = pd.DataFrame(E.DESC["cap_same_partition"])


# ---------------------------------------------------------------------------------------------------------------------
def _ols_cluster(y, X, clusters):
    """OLS on demeaned data with a one- or multi-way clustered sandwich (Cameron, Gelbach and Miller)."""
    XtX = X.T @ X
    b = np.linalg.solve(XtX, X.T @ y)
    e = y - X @ b
    inv = np.linalg.inv(XtX)
    n, kx = X.shape

    def meat(g):
        codes, idx = np.unique(g, return_inverse=True)
        S = np.zeros((len(codes), kx))
        np.add.at(S, idx, X * e[:, None])
        G = len(codes)
        return (S.T @ S) * G / (G - 1) * (n - 1) / (n - kx), G
    if len(clusters) == 1:
        M, _ = meat(clusters[0])
    else:
        M1, _ = meat(clusters[0])
        M2, _ = meat(clusters[1])
        M12, _ = meat(np.char.add(np.char.add(clusters[0].astype(str), "|"), clusters[1].astype(str)))
        M = M1 + M2 - M12
    V = inv @ M @ inv
    return b, V


def fit_trend(d, dep, regs, sheet, panel, col, req, role, cl="CL2", alt=()):
    """L12: cell (odp) fixed effect and cell-specific linear trend, plus origin x destination x year."""
    rec = dict(sheet=sheet, panel=panel, col=col, fe="L12", cluster=cl, dep=dep, regs=list(regs), request=req, role=role, sample="",
               weights="", cells={}, tests={}, alt={}, n=0, r2=np.nan, r2w=np.nan, status="ok", contrasts={})
    x = d.dropna(subset=[dep] + list(regs)).copy()
    x["t"] = x["year"].astype(float) - 2015
    nobs = x.groupby("odp")["t"].transform("size")
    x = x[nobs >= 3].copy()                                  # a cell with two years has no residual variation around its trend
    cols = [dep] + list(regs)
    M = x[cols].to_numpy(float)
    ody = pd.factorize(x["ody"])[0].reshape(-1, 1).astype(np.uint64)
    cell = pd.factorize(x["odp"])[0]
    t = x["t"].to_numpy()
    w = np.ones(len(x))
    for it in range(200):
        prev = M.copy()
        M, _ = demean(M, ody, w)
        g = pd.DataFrame(M).assign(c=cell, t=t)
        mt = g.groupby("c")["t"].transform("mean").to_numpy()
        tc = t - mt
        mm = g.groupby("c")[list(range(M.shape[1]))].transform("mean").to_numpy()
        Mc = M - mm
        cov = pd.DataFrame(Mc * tc[:, None]).groupby(cell).transform("sum").to_numpy()
        var = pd.Series(tc * tc).groupby(cell).transform("sum").to_numpy()
        slope = cov / np.where(var > 0, var, np.nan)[:, None]
        M = Mc - np.nan_to_num(slope) * tc[:, None]
        if np.nanmax(np.abs(M - prev)) < 1e-7:
            break
    y, X = M[:, 0], M[:, 1:]
    CLMAP = {"CL2": ("od", "hs4"), "CL2-hs6": ("od", "hs"), "CL2-d": ("destc", "hs4"), "CL-od": ("od",), "CL2-kl": ("od", "srcg")}
    try:
        b, V = _ols_cluster(y, X, [x[c].astype(str).to_numpy() for c in CLMAP[cl]])
        se = np.sqrt(np.diag(V))
        rec["cells"] = {v: (float(b[i]), float(se[i]), float(2 * norm.sf(abs(b[i] / se[i])))) for i, v in enumerate(regs)}
        for a in alt:
            _, Va = _ols_cluster(y, X, [x[c].astype(str).to_numpy() for c in CLMAP[a]])
            sa = np.sqrt(np.diag(Va))
            rec["alt"][a] = {v: (float(sa[i]), float(2 * norm.sf(abs(b[i] / sa[i])))) for i, v in enumerate(regs)}
        rec["n"] = len(x)
        rec["singletons"] = int(len(d.dropna(subset=[dep] + list(regs))) - len(x))
    except Exception as ex:  # noqa: BLE001
        rec["status"] = "Not estimated: " + str(ex)[:100]
    E.REGS.append(rec)
    print(f"   {sheet} {panel[:50]} L12 N={rec['n']:,} " + " ".join(f"{v}:{c[0]:+.3f}({c[2]:.3f})" for v, c in list(rec["cells"].items())[:3]))
    return rec


def ladder_fit(d, dep, regs, rung, sheet, panel, req, role="descriptive"):
    if rung == "L12":
        return fit_trend(d, dep, regs, sheet, panel, rung, req, role, alt=("CL2-hs6", "CL2-d", "CL-od"))
    E.FE[rung] = LADDER[rung]
    return fit(d, dep, regs, rung, sheet, panel, rung, req, role, alt_cl=("CL2-hs6", "CL2-d", "CL-od"))


def step_ladder(od):
    req = "V7-13"
    traits = ["FIELD", "PROC", "DIFF", "DIFFL", "PCI4A_z", "PCI6_z", "ubiq_z", "KLhi_s"]
    for reg, deps in (("lnN", ["lnX", "lnXL"]), ("D", ["lnX", "lnXL"])):
        for dep in deps:
            base = race_base(od, reg, dep)
            for tr in traits:
                if tr == "KLhi_s":
                    for st in ("Farm", "Processing"):
                        x = base[(base["stage"] == st) & base["KLhi_s"].notna()].copy()
                        x["RxT"] = x[reg] * x[tr]
                        for rung in LADDER:
                            ladder_fit(x, dep, [reg, "RxT"], rung, "15.6", f"A. Each trait alone: {DEPS[dep]} on {reg} and {reg} x KLhi_s, {st} stage", req)
                    continue
                x = base if tr != "PCI6_z" else base[base["PCI6_z"].notna()]
                x = x[x[tr].notna()].copy()
                x["RxT"] = x[reg] * x[tr]
                for rung in LADDER:
                    ladder_fit(x, dep, [reg, "RxT"], rung, "15.6", f"A. Each trait alone: {DEPS[dep]} on {reg} and {reg} x {tr}", req)
                del x
                gc.collect()
    # B. horse races: column (10) of V7-06 and the horse race by stage of V7-12 D
    for reg, deps in (("lnN", ["lnX", "lnXL"]), ("D", ["lnXL"])):
        for dep in deps:
            base = race_base(od, reg, dep)
            terms = ["PCI4A_z", "DIFF", "FIELD", "PROC"]
            x = base.copy()
            for t in terms:
                x[f"{reg}x{t}"] = x[reg] * x[t]
            for rung in LADDER:
                ladder_fit(x, dep, [reg] + [f"{reg}x{t}" for t in terms], rung, "15.6", f"B. Horse race, column (10): {DEPS[dep]} on {reg}", req)
            for st in ("Farm", "Processing"):
                terms = ["PCI4A_z", "DIFF", "FIELD", "KLhi_s"]
                x = base[(base["stage"] == st) & base["KLhi_s"].notna()].copy()
                for t in terms:
                    x[f"{reg}x{t}"] = x[reg] * x[t]
                for rung in LADDER:
                    ladder_fit(x, dep, [reg] + [f"{reg}x{t}" for t in terms], rung, "15.6", f"B. Horse race by stage, {st}: {DEPS[dep]} on {reg}", req)


# ---------------------------------------------------------------------------------------------------------------------
def odpy_with_panel(od):
    pB = pd.read_parquet(V6 / "ev6_B_panel.parquet", columns=["country_orig", "dest", "hs", "year", "NEWL", "Dotros", "D"])
    pB = pB.rename(columns={"dest": "country_dest", "D": "Dp"})
    return od.merge(pB, on=["country_orig", "country_dest", "hs", "year"], how="left")


def step_dest(od):
    req = "V7-10"
    d0 = odpy_with_panel(od)
    for dep, cond in (("lnXL", lambda x: x["lnXL"].notna()), ("lnNL", lambda x: x["lnNL"].notna()), ("NEWL", lambda x: x["NEWL"].notna())):
        d = d0[cond(d0) & d0["Dotros"].notna()].copy()
        fit(d, dep, ["D", "Dotros"], "FE4", "16.2", f"Total: {dep} on D and Dotros", "FE4", req, "exploratory")
        for col in ("type", "rauch_bin_lib", "high_PCI"):
            x = d.copy()
            x[col] = x[col].fillna("Not classified")
            regs = []
            for g in sorted(x[col].unique()):
                for r in ("D", "Dotros"):
                    v = f"{r}_{''.join(ch for ch in g if ch.isalnum())[:14]}"
                    x[v] = x[r] * (x[col] == g)
                    regs.append(v)
            fit(x, dep, regs, "FE4", "16.2", f"By {col}: {dep} on D x group and Dotros x group", "FE4", req, "exploratory")


# ---------------------------------------------------------------------------------------------------------------------
def step_tier2(od, op):
    # V6-22 leads and lags
    req = "V6-22"
    pB = pd.read_parquet(V6 / "ev6_B_panel.parquet", columns=["country_orig", "dest", "hs", "year", "D", "N"]).rename(columns={"dest": "country_dest"})
    pB = pB.sort_values(["country_orig", "country_dest", "hs", "year"])
    g = pB.groupby(["country_orig", "country_dest", "hs"])
    pB["D_lag"], pB["D_lead"] = g["D"].shift(1), g["D"].shift(-1)
    d = od.merge(pB[["country_orig", "country_dest", "hs", "year", "D_lag", "D_lead"]], on=["country_orig", "country_dest", "hs", "year"], how="left")
    d = d[d["year"].between(2013, 2017)]
    for dep in DEPS:
        x = d[d[dep].notna() & d["D_lag"].notna() & d["D_lead"].notna()]
        fit(x, dep, ["D_lag", "D", "D_lead"], "FE4", "13.4", f"A. {DEPS[dep]} on D in t - 1, t and t + 1", "FE4", req, "exploratory", cl="CL-od")
    s = od.sort_values(["odp", "year"]).copy()
    gg = s.groupby("odp")
    consec = gg["year"].diff() == 1                       # differences only between consecutive years
    for v in ("lnX", "lnXL", "lnN"):
        s[f"d_{v}"] = gg[v].diff().where(consec)
    gg = s.groupby("odp")
    s["dlnN_lead"], s["dlnN_lag"] = gg["d_lnN"].shift(-1), gg["d_lnN"].shift(1)
    # N >= 1 in the four years t - 2 to t + 1 (rows are cells with X > 0; the four rows must be consecutive years)
    s["Nmin4"] = gg["N"].transform(lambda z: z.rolling(4, min_periods=4).min()).groupby(s["odp"]).shift(-1)
    s["span4"] = (gg["year"].transform(lambda z: z.rolling(4, min_periods=4).max() - z.rolling(4, min_periods=4).min())).groupby(s["odp"]).shift(-1)
    s["Npos4"] = (s["Nmin4"] >= 1) & (s["span4"] == 3)
    for dep in ("lnX", "lnXL"):
        x = s[s["Npos4"] & s[f"d_{dep}"].notna() & s["dlnN_lead"].notna() & s["dlnN_lag"].notna()].copy()
        fit(x, f"d_{dep}", ["dlnN_lead", "d_lnN", "dlnN_lag"], "ody", "13.4", f"B. Delta {DEPS[dep]} on Delta ln N in t + 1, t, t - 1", "ody", req,
            "exploratory", cl="CL2")
        for tr in ("PCI4A_z", "FIELD"):
            z = x[x[tr].notna()].copy()
            for v in ("dlnN_lead", "d_lnN", "dlnN_lag"):
                z[f"{v}x"] = z[v] * z[tr]
            fit(z, f"d_{dep}", ["dlnN_lead", "d_lnN", "dlnN_lag", "dlnN_leadx", "d_lnNx", "dlnN_lagx"], "ody", "13.4",
                f"B. Delta {DEPS[dep]} on Delta ln N in t + 1, t, t - 1, and x {tr}", "ody", req, "exploratory", cl="CL2")
    # V6-23 destination traits
    req = "V6-23"
    inc = pd.read_stata(W.RAW / "WB_Income_group.dta")
    hi = set(inc.loc[inc["income_group"] == "High income", "iso3"])
    od["hi_d"] = od["country_dest"].isin(hi).astype(float)
    od["lac_d"] = od["country_dest"].isin(W.LAC_CODES).astype(float)
    for dep in DEPS:
        d = E.asoc_sample(od, "lnN", dep).copy()
        for v in ("hi_d", "lac_d", "PCI4A_z"):
            d[f"lnNx{v}"] = d["lnN"] * d[v]
        for lab, regs in (("ln N x hi_d", ["lnN", "lnNxhi_d"]), ("ln N x lac_d", ["lnN", "lnNxlac_d"]),
                          ("ln N x hi_d and ln N x PCI4A_z", ["lnN", "lnNxhi_d", "lnNxPCI4A_z"]),
                          ("ln N x lac_d and ln N x PCI4A_z", ["lnN", "lnNxlac_d", "lnNxPCI4A_z"]),
                          ("ln N x hi_d, ln N x lac_d and ln N x PCI4A_z", ["lnN", "lnNxhi_d", "lnNxlac_d", "lnNxPCI4A_z"])):
            for fe in ("FE4", "FE6"):
                fit(d.dropna(subset=regs), dep, regs, fe, "13.5", f"{DEPS[dep]} on ln N and {lab}", fe, req, "exploratory")
    # V6-24 complexity within the stage
    req = "V6-24"
    od["stage_C1"] = np.where(od["stage"].isin(["Farm", "Processing"]) & od["high_PCI"].isin(["High", "Low"]),
                              od["stage"] + " x " + od["high_PCI"], "Not classified")
    asoc_groups(od, "stage_C1", "13.6", "Stage x high_PCI (C1)", req, fes=("FE4", "FE6"), regs=("lnN",),
                pairs=(("Farm x High", "Farm x Low"), ("Processing x High", "Processing x Low")))
    # V6-25 position in the chain: processing_degree_v2 (BICO not available)
    req = "V6-25"
    pdv2 = od["processing_degree"].copy()
    h4 = od["hs4"].astype(str)
    pdv2 = pdv2.where(~(h4.between("2301", "2308") | h4.between("1701", "1703")) | (od["stage"] != "Processing"), "First processing")
    od["processing_degree_v2"] = pdv2
    asoc_groups(od, "processing_degree_v2", "13.7", "processing_degree_v2", req, role="descriptive", fes=("FE4", "FE6"), regs=("lnN",),
                pairs=(("Primary", "First processing"), ("First processing", "Further processing")))
    E.DESC["bico"] = "BICO (Bulk, Intermediate, Consumer oriented) not available: the USDA FAS BICO HS list could not be obtained."
    # V6-26 foreign and domestic
    req = "V6-26"
    for dep in DEPS:
        d = od[od[dep].notna()].copy()
        for fe in ("FE3", "FE4", "FE5", "FE6"):
            fit(d, dep, ["DF", "DD"], fe, "13.8", f"{DEPS[dep]} on DF and DD", fe, req, "exploratory", cl="CL-od")
    # V6-27 parent market, V6-29 top 20 groups
    s = pd.read_parquet(V4 / "sector.parquet").rename(columns={"hs07_6d": "hs", "dest": "country_dest"})
    s = s[s["hs2"].between(1, 24) & (s["ot"] != "local")]
    s["grp"] = s["parent_key"].fillna("").astype(str)
    s.loc[s["grp"] == "", "grp"] = s["ID_Orbis_DNB"].fillna("").astype(str)
    s.loc[s["grp"] == "", "grp"] = s["firm"].astype(str)
    s["home"] = (s["iso3_parent"].fillna("") == s["country_dest"]).astype(int)
    k = ["country_orig", "country_dest", "hs", "year"]
    hm = s.groupby(k).agg(Dhome=("home", "max"), nm=("firm", "nunique"), nh=("home", "sum")).reset_index()
    fx = s[s["ot"] == "ext"].groupby("grp")["value_fob"].sum().sort_values(ascending=False)
    top20 = set(fx.head(20).index)
    s["t20"] = (s["grp"].isin(top20) & (s["ot"] == "ext")).astype(int)
    t2 = s.groupby(k).agg(D20=("t20", "max"), n20=("t20", "sum"), nn=("t20", "size")).reset_index()
    d = od.merge(hm, on=k, how="left").merge(t2, on=k, how="left")
    d[["Dhome", "D20"]] = d[["Dhome", "D20"]].fillna(0)
    # another MNE: an MNE row that is not of the parent country (not top 20)
    oth_h = s[s["home"] == 0].groupby(k).size().rename("oh")
    oth_t = s[s["t20"] == 0].groupby(k).size().rename("ot20")
    d = d.merge(oth_h, left_on=k, right_index=True, how="left").merge(oth_t, left_on=k, right_index=True, how="left")
    d["Dothm"] = (d["oh"].fillna(0) > 0).astype(float)
    d["Doth"] = (d["ot20"].fillna(0) > 0).astype(float)
    req = "V6-27"
    for dep in DEPS:
        x = d[d[dep].notna()]
        for fe in ("FE3", "FE4", "FE5", "FE6"):
            fit(x, dep, ["Dhome", "Dothm"], fe, "13.9", f"{DEPS[dep]} on Dhome and Dothm", fe, req, "exploratory", cl="CL-od")
    sv = s.merge(od[["country_orig", "country_dest", "hs", "year", "high_PCI", "rauch_bin_lib", "type"]].drop_duplicates(), on=k, how="left")
    rows = []
    for col in ("high_PCI", "rauch_bin_lib", "type"):
        for gname, y in sv.groupby(sv[col].fillna("Not classified")):
            rows.append({"Cut": col, "Group": gname, "MNE exports (US$ million)": y["value_fob"].sum() / 1e6,
                         "Share going to the country of the parent (%)": 100 * y.loc[y["home"] == 1, "value_fob"].sum() / max(y["value_fob"].sum(), 1)})
    E.DESC["parent_market"] = pd.DataFrame(rows)
    req = "V6-29"
    for dep in DEPS:
        x = d[d[dep].notna()].copy()
        for fe in ("FE3", "FE4", "FE5", "FE6"):
            fit(x, dep, ["D20", "Doth"], fe, "13.11", f"Total: {DEPS[dep]} on D20 and Doth", fe, req, "exploratory", cl="CL2")
            z = x[x["high_PCI"].isin(["High", "Low"])].copy()
            for r in ("D20", "Doth"):
                for gname in ("High", "Low"):
                    z[f"{r}_{gname}"] = z[r] * (z["high_PCI"] == gname)
            fit(z, dep, ["D20_High", "D20_Low", "Doth_High", "Doth_Low"], fe, "13.11", f"By high_PCI (C1): {DEPS[dep]} on D20 and Doth x group", fe,
                req, "exploratory", cl="CL2", tests=[("D20 High = Low", "D20_High", "D20_Low")])
    o20 = s[s["t20"] == 1].groupby(["country_orig", "hs", "year"]).size().rename("n20").reset_index()
    o = op.merge(o20, on=["country_orig", "hs", "year"], how="left")
    o["D20_opy"] = (o["n20"].fillna(0) > 0).astype(float)
    o = o[o["PCI4A_z"].notna()]
    for fk in E.FL:
        fit(o, "D20_opy", ["PCI4A_z"], fk, "13.11", "LOC: D20_opy on PCI4A_z", fk, req, "exploratory", cl="CL-hs4")
    E.DESC["top20_groups"] = pd.DataFrame({"group key": list(fx.head(20).index), "agricultural exports of foreign affiliates 2012-2018 (US$ million)": fx.head(20).values / 1e6})


# ---------------------------------------------------------------------------------------------------------------------
def step_basecmp(od, op):
    """V7-00 D: T1 to T4 with PCI6_alt (the v6 index, HS 2017 2018-2024, taken to HS 2007) on the HS 2007 base."""
    req = "V7-00"
    for dep in DEPS:
        d = E.asoc_sample(od, "lnN", dep)
        d = d[d["PCI6_alt_z"].notna()].copy()
        d["RxPCI6"] = d["lnN"] * d["PCI6_alt_z"]
        fit(d, dep, ["lnN", "RxPCI6"], "FE4", "10.4", f"D. {'T2' if dep == 'lnXL' else 'T3'} with PCI6_alt: {DEPS[dep]} on ln N and ln N x PCI6_alt",
            "FE4", req, "diagnostic", alt_cl=("CL-od", "CL2-hs6"))
    o = op[op["PCI6_alt_z"].notna()].copy()
    fit(o, "S", ["PCI6_alt_z"], "FL1", "10.4", "D. T1 with PCI6_alt: S on PCI6_alt", "FL1", req, "diagnostic", cl="CL-hs6")
    fit(o, "S", ["PCI6_alt_z"], "FL1", "10.4", "D. T1 with PCI6_alt, weighted by X_opy: S on PCI6_alt", "FL1", req, "diagnostic", cl="CL-hs6", w="X")
    for dep in DEPS:
        d = od[(od["N"] >= 1) & od[dep].notna() & od["PCI6_alt_z"].notna() & od["DIFF"].notna() & od["stage"].isin(["Farm", "Processing"])].copy()
        terms = ["PCI6_alt_z", "DIFF", "FIELD", "PROC"]
        for t in terms:
            d[f"lnNx{t}"] = d["lnN"] * d[t]
        fit(d, dep, ["lnN"] + [f"lnNx{t}" for t in terms], "FE4", "10.4", f"D. T4 with PCI6_alt: {DEPS[dep]} on ln N and ln N x traits, column (10)",
            "FE4", req, "diagnostic")


# ---------------------------------------------------------------------------------------------------------------------
def step_infer():
    """V6-31: wild cluster bootstrap and randomization p for NEWL, average 0 to 2, product cells, EV2, R(g) and R+(g)."""
    req = "V6-31"
    st = pd.read_stata(V7 / "ev7_A_stk.dta", columns=["cell", "stack", "year", "k", "treat", "inR", "inRp", "country_orig", "type", "NEWL"])
    evs = ["m4", "m3", "m2", "p0", "p1", "p2", "p3", "p4"]
    rng = np.random.default_rng(20261130)
    rows = []
    for rule, flag in (("R(g)", "inR"), ("R+(g)", "inRp")):
        d = st[(st[flag] == 1) & st["NEWL"].notna()].copy()
        d["cs"] = pd.factorize(d["cell"].astype(str) + "_" + d["stack"].astype(str))[0]
        d["oys"] = pd.factorize(d["country_orig"] + "_" + d["year"].astype(str) + "_" + d["stack"].astype(str))[0]

        def design(treat):
            X = np.column_stack([(treat * (d["k"].values == (-int(e[1]) if e[0] == "m" else int(e[1])))).astype(float) for e in evs])
            return X
        fl = np.column_stack([d["cs"].values, d["oys"].values]).astype(np.uint64)
        w = np.ones(len(d))
        a = np.zeros(len(evs))
        a[evs.index("p0")] = a[evs.index("p1")] = a[evs.index("p2")] = 1 / 3

        def est(treat):
            X = design(treat)
            M, _ = demean(np.column_stack([d["NEWL"].values.astype(float), X]), fl, w)
            y, Xd = M[:, 0], M[:, 1:]
            keep = Xd.std(axis=0) > 1e-12
            b = np.zeros(len(evs))
            bb, *_ = np.linalg.lstsq(Xd[:, keep], y, rcond=None)
            b[keep] = bb
            return b, y, Xd, keep
        b, y, Xd, keep = est(d["treat"].values)
        avg = float(a @ b)
        # wild cluster bootstrap (unrestricted, Rademacher, clusters = cells)
        Xk = Xd[:, keep]
        ak = a[keep]
        inv = np.linalg.pinv(Xk.T @ Xk)
        e = y - Xk @ b[keep]
        cl = pd.factorize(d["cell"])[0]
        G = cl.max() + 1

        def se_of(res):
            S = np.zeros((G, Xk.shape[1]))
            np.add.at(S, cl, Xk * res[:, None])
            V = inv @ (S.T @ S) @ inv * G / (G - 1)
            return float(np.sqrt(ak @ V @ ak))
        se0 = se_of(e)
        t0 = avg / se0
        ts = []
        for _ in range(999):
            v = rng.choice([-1.0, 1.0], size=G)[cl]
            ys = Xk @ b[keep] + e * v
            bs = inv @ (Xk.T @ ys)
            es = ys - Xk @ bs
            ts.append((float(ak @ bs) - avg) / se_of(es))
        p_wild = float((np.abs(ts) >= abs(t0)).mean())
        # randomization: permute Treat among the cells of each stack within origin x type
        cells = d.drop_duplicates(["cell", "stack"])[["cell", "stack", "country_orig", "type", "treat"]].copy()
        cells["type"] = cells["type"].fillna("NA")
        perm_avg = []
        for _ in range(1000):
            cells["tp"] = cells.groupby(["stack", "country_orig", "type"])["treat"].transform(lambda s: rng.permutation(s.values))
            tp = d[["cell", "stack"]].merge(cells[["cell", "stack", "tp"]], on=["cell", "stack"], how="left")["tp"].values
            bp, *_ = est(tp)
            perm_avg.append(float(a @ bp))
        p_rand = float((np.abs(perm_avg) >= abs(avg)).mean())
        rows.append({"Rule": rule, "Average 0-2 of NEWL": avg, "SE (CL-op)": se0, "p (analytic, CL-op)": float(2 * norm.sf(abs(t0))),
                     "p wild cluster bootstrap (999, Rademacher, CL-op)": p_wild, "p randomization (1,000 permutations within stack x origin x type)": p_rand,
                     "Observations": len(d)})
        print(rows[-1])
    E.DESC["inference"] = pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------------
def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    steps = [a for a in sys.argv[1:] if not a.startswith("-")] or ["c4", "race4", "loc4", "cap", "dest", "tier2", "basecmp", "infer", "ladder"]
    od, op = load() if any(s != "infer" for s in steps) else (None, None)
    for st in steps:
        E.REGS.clear()
        E.DESC.clear()
        t0 = time.time()
        {"c4": lambda: step_c4(od, op), "race4": lambda: step_race4(od), "loc4": lambda: step_loc4(op), "cap": lambda: step_cap(od, op),
         "ladder": lambda: step_ladder(od), "dest": lambda: step_dest(od), "tier2": lambda: step_tier2(od, op),
         "basecmp": lambda: step_basecmp(od, op), "infer": step_infer}[st]()
        pickle.dump(E.REGS.copy(), open(OUT / f"v7_regs_{st}.pkl", "wb"))
        pickle.dump(E.DESC.copy(), open(OUT / f"v7_desc_{st}.pkl", "wb"))
        print(f"== {st}: {len(E.REGS)} regressions ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
