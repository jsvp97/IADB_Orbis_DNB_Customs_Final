"""Round v8 (2026-12-01): select every event-study figure of the v7 workbook that shows a clear pattern and sort it by topic.

Reads the numbers behind each figure (sheet '8.2 Figure data, after entry') and the figure index (sheet '8.0 Figure index') of
docs/notes/WP_paperagro_v7_master_estimates.xlsx (HS 2007 base) and classifies each series of each panel (one estimation x outcome
x group) with a fixed rule:

  strong    no coefficient at k = -3, -2 significant at 5 percent; at least two of k = 0, 1, 2 significant with the same sign and
            none with the other sign; the three post coefficients share that sign; max |pre| < 0.5 x mean |post|.
  moderate  no pre problem and (one of k = 0..2 significant, the three with the same sign, and k = 3 or 4 significant with that sign);
            or strong except that k = -4 is significant or the pre coefficients are large next to the effect.
  pretrend  a post coefficient significant but a pre coefficient (k = -3, -2) significant too.
  null      the rest.
Standard errors come from the 95 percent intervals ((upper - lower) / 3.92). Outcomes that move by construction at entry (number of
MNEs, at least one MNE, new exporters to the same destination / other destinations) are 'mechanical'. Placebo estimations and the
pre-entry trend version (pt, which fails its checks; record v7 section 7b) are never selected as story; placebos are copied to their
own folder with their verdict.

Output: docs/notes/v8/<topic>/ with a PNG copy of each selected figure (prefix A_ strong, B_ moderate; PDFs stay in figures_v7),
docs/notes/v8/v8_event_study_selection.xlsx (every series with its class, and every figure with its topics) and a CSV twin.

Run: python wp_agro_v8_select.py   (no environment variables needed; it reads the HS 2007 workbook).
"""
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"C:\Sebas BID\Orbis_DNB_Customs_Final")
NOTES = ROOT / "docs" / "notes"
WB = NOTES / "WP_paperagro_v7_master_estimates.xlsx"
V8 = NOTES / "v8"

V6X = NOTES / "v6_variant_figures_hs07"   # v6x_fig01-19 redrawn on the HS 2007 base by wp_agro_v8_v6x_figures.py

MECH = {"Number of MNEs", "At least one MNE (0/1)", "Product cells", "Destination cells", "First stage: number of MNEs",
        "First stage: at least one MNE (0/1)",
        "New local exporters to a destination already served by an MNE", "New local exporters to other destinations"}

TOPICS = {
    "T01": "01_primera_etapa_entrada_MNE",
    "T02": "02_producto_exportaciones_totales",
    "T03": "03_producto_exportaciones_firmas_locales",
    "T04": "04_producto_exportadores_locales_y_nuevos",
    "T05": "05_producto_margen_extensivo_y_salida",
    "T06": "06_destino_expansion_de_destinos",
    "T07": "07_heterogeneidad_por_producto",
    "T08": "08_segunda_y_ultima_MNE",
    "T09": "09_derrames_otros_productos_de_la_partida",
    "T10": "10_robustez_tendencia_lineal",
    "T11": "11_placebos",
}


def load():
    f = pd.read_excel(WB, sheet_name="8.2 Figure data, after entry", header=2)
    ix = pd.read_excel(WB, sheet_name="8.0 Figure index", header=3)
    ix["stem"] = ix["File"].str.replace(".png and .pdf", "", regex=False)
    return f, ix


V6X_OUT = {"NEWL": "New local exporters", "anyXL": "Local firms export (0/1)", "lnX": "ln exports of all firms",
           "first_stage_N": "First stage: number of MNEs", "first_stage_D": "First stage: at least one MNE (0/1)"}


def load_v6x():
    """The team's v6 variant figures, redrawn on the HS 2007 base, in the layout of sheet 8.2 (Folder and Title added)."""
    f = V6X / "v6x_figure_data.csv"
    if not f.exists():
        return pd.DataFrame()
    d = pd.read_csv(f, keep_default_na=False, na_values=[""])
    d = d[d["se"].notna()]
    out = pd.DataFrame({"Figure file": d["figure"], "Panel": d["panel"].fillna(""), "Series": d["series"].fillna(""),
                        "Years since entry": d["k"].astype(float), "Coefficient": d["b"],
                        "Lower 95": d["b"] - 1.96 * d["se"], "Upper 95": d["b"] + 1.96 * d["se"]})
    out["Folder"] = "v6_variant_figures_hs07"
    lev = np.where(out["Figure file"].str.contains("destination") | out["Panel"].str.startswith("Destination"), "destination cells", "product cells")
    out["Title"] = out["Figure file"] + " (" + lev + ", v6 design, HS 2007)"
    # outcome for single-panel and by-group figures comes from the file name
    one = out["Panel"].eq("") | out["Figure file"].str.contains("by_group|NEWL_by|NEWL_without|NEWL_inference")
    nm = out["Figure file"].str.extract(r"(NEWL|anyXL|lnX|first_stage_N|first_stage_D)")[0].map(V6X_OUT)
    out["Outcome_v6x"] = np.where(one, nm, "")
    out["Panel"] = out["Panel"].str.replace(r"^(Product|Destination): ", "", regex=True)
    return out


def locate(folder, stem):
    for base in (NOTES, NOTES / "figures_v7"):
        p = base / folder / f"{stem}.png"
        if p.exists():
            return p
    return None


def design(folder, stem):
    if folder.startswith("inherited_v5"):
        return "v5"
    if "_pt" in folder.split("/")[-1]:
        return "v7pt"
    if "_lt" in folder.split("/")[-1]:
        return "v7lt"
    if folder.startswith("v6_variant_figures"):
        return "v6x"
    if folder.startswith("inherited_v6") or re.match(r"figures_v7/all_event_studies/12\.", folder):
        return "v6"
    return "v7"


def level(folder, stem, title):
    t = str(title).lower()
    if folder.startswith("v6_variant_figures"):
        return "B" if "(destination cells" in t else "A"
    if stem.startswith("destination_") or "destination cells" in t[:40]:
        return "B"
    if stem.startswith("product_") or "product cells" in t[:30]:
        return "A"
    last = folder.split("/")[-1]
    if re.search(r"(_B$|^12\.3|^16\.|^17_B)", last) or stem.startswith("v7_ev_B"):
        return "B"
    if re.search(r"(_A$|^12\.[12]|^13\.|^14\.|^17_A)", last) or stem.startswith("v7_ev_A"):
        return "A"
    if "15.4" in last:
        return "B" if "_EV6" in stem else "A"
    return "A"


DIMS = {"cx_t13", "high_PCI", "type", "stage_KL", "rauch_bin_lib", "high_PCI6", "rauch_bin_con", "rauch_full_con"}


def outcome(panel, title, ov=""):
    if isinstance(ov, str) and ov:
        return ov
    if panel in DIMS:
        m = re.search(r":\s*(.+?) by product group", str(title))
        return m.group(1).strip() if m else str(panel)
    if isinstance(panel, str) and panel.strip():
        return panel.split("\n")[-1].strip()
    return str(title).split(",")[0].strip()


GROUP_FOLDERS = ("by_group", "12.5", "15.4", "het7", "hetplc7", "2_capital_intensity")
GROUP_STEMS = ("v7_fig3", "v6_fig7", "fig5_by_capital", "v6x_fig08", "v6x_fig09", "v6x_fig10", "v6x_fig11", "v6x_fig12", "v6x_fig17",
               "v6x_fig18", "v6x_fig19", "v7_ev_A_NEWL_g", "v7_ev_A_anyXL_g", "v7_ev_A_lnX_g", "v7_ev_B_NEWL_g",
               "v7_ev_B_lnNL_g", "v7_ev_B_lnX_g")


def kind(folder, stem, title, series=""):
    sl = str(series).lower()
    if "placebo" in sl:
        return "placebo"
    if sl == "real event":
        return "main"
    low = (folder + " " + stem + " " + str(title)).lower()
    if "placebo" in low or "rpplc" in low or "plc" in folder.split("/")[-1]:
        return "placebo"
    if any(g in folder for g in GROUP_FOLDERS) or stem.startswith(GROUP_STEMS):
        return "group"
    return "main"


def topic_of(r):
    if r["kind"] == "placebo":
        return "T11"
    if r["design"] == "v7lt" or r["Figure file"].startswith("v7_fig8"):
        return "T10"
    o = r["outcome"].lower()
    folder, title = r["Folder"], str(r["Title"]).lower()
    if r["kind"] == "group":
        return "T07"
    if "second mne" in o or "last mne" in o or "/13.3" in folder or "/13.12" in folder or "second" in folder or "last" in folder.split("/")[-1]:
        return "T08"
    if "other hs6 of the heading" in o or "ring" in folder or "/13.1" == folder[-5:] or "neighbour" in title:
        return "T09"
    if r["level"] == "B":
        return "T06"
    if o.startswith(("ln exports of all", "ln x", "exports of all", "destinations reached by all", "new destinations of all")) or o == "ln x":
        return "T02"
    if ("local" in o and ("exports of local" in o or "share of exports" in o or "destinations" in o)) or o.startswith("ln xl"):
        return "T03"
    if "local firms export (0/1)" in o or "stop exporting" in o or "still export" in o or "survival" in o or "anyxl" in o or "k3" in o:
        return "T05"
    return "T04"


def classify(g):
    k = g.set_index("Years since entry")
    b = k["Coefficient"]
    se = (k["Upper 95"] - k["Lower 95"]) / 3.92
    z = (b / se.replace(0, np.nan)).fillna(0)
    get = lambda s, kk: s.get(kk, np.nan)
    pre = [kk for kk in (-3, -2) if kk in k.index and se.get(kk, 0) > 0]
    post = [kk for kk in (0, 1, 2) if kk in k.index and se.get(kk, 0) > 0]
    if len(post) < 2:
        return {"cls": "no data", "sign": "", "pre_max_abs_z": np.nan, "pre4_sig": False, "n_post_sig": 0, "mean_post": np.nan,
                "b0": np.nan, "b1": np.nan, "b2": np.nan, "b_m3": np.nan, "b_m2": np.nan}
    pre_bad = any(abs(z[kk]) >= 1.96 for kk in pre)
    pre4_bad = (-4 in k.index) and se.get(-4, 0) > 0 and abs(z[-4]) >= 1.96
    npos = sum(z[kk] >= 1.96 for kk in post)
    nneg = sum(z[kk] <= -1.96 for kk in post)
    sgn = 1 if npos > nneg else (-1 if nneg > npos else 0)
    same = sgn != 0 and all(np.sign(b[kk]) == sgn for kk in post)
    mean_post = float(np.mean([b[kk] for kk in post]))
    pre_small = (max([abs(b[kk]) for kk in pre], default=0) < 0.5 * abs(mean_post)) if mean_post != 0 else False
    late = [kk for kk in (3, 4) if kk in k.index and se.get(kk, 0) > 0]
    late_ok = any(z[kk] * sgn >= 1.96 for kk in late) if sgn else False
    two = (npos >= 2 and nneg == 0) or (nneg >= 2 and npos == 0)
    if not pre_bad and two and same and pre_small and not pre4_bad:
        cls = "strong"
    elif not pre_bad and ((two and same) or ((npos + nneg) == 1 and same and late_ok)):
        cls = "moderate"
    elif pre_bad and (npos + nneg) >= 1:
        cls = "pretrend"
    else:
        cls = "null"
    return ({"cls": cls, "sign": {1: "+", -1: "-", 0: ""}[sgn], "pre_max_abs_z": max([abs(z[kk]) for kk in pre], default=0),
                      "pre4_sig": bool(pre4_bad), "n_post_sig": int(npos + nneg), "mean_post": round(mean_post, 4),
                      "b0": round(get(b, 0), 4), "b1": round(get(b, 1), 4), "b2": round(get(b, 2), 4),
                      "b_m3": round(get(b, -3), 4), "b_m2": round(get(b, -2), 4)})


def main():
    f, ix = load()
    # the same file name can sit in two folders (main and placebo / cohort): match the n-th block of a name in 8.2 with the n-th
    # entry of that name in 8.0 (both are written in drawing order)
    blk = (f["Figure file"] != f["Figure file"].shift()).cumsum()
    first = f.groupby(blk)["Figure file"].transform("first")
    order = blk.groupby(first).rank(method="dense").astype(int)
    f = f.assign(occ=order.values)
    ix = ix.assign(occ=ix.groupby("stem").cumcount() + 1)
    m = f.merge(ix[["stem", "occ", "Folder", "Title"]], left_on=["Figure file", "occ"], right_on=["stem", "occ"], how="left")
    print("rows without folder:", int(m["Folder"].isna().sum()))
    m["Panel"] = m["Panel"].fillna("")
    m["Series"] = m["Series"].fillna("")
    m["Outcome_v6x"] = ""
    x = load_v6x()
    if len(x):
        m = pd.concat([m, x], ignore_index=True)
    m = m[m["Years since entry"].notna()]
    keys = ["Figure file", "Folder", "Title", "Panel", "Series", "Outcome_v6x"]
    recs = []
    for key, g in m.groupby(keys, dropna=False, sort=False):
        g = g.drop_duplicates("Years since entry")
        recs.append({**dict(zip(keys, key)), **classify(g)})
    u = pd.DataFrame(recs)
    u["design"] = [design(fo, st) for fo, st in zip(u["Folder"], u["Figure file"])]
    u["level"] = [level(fo, st, t) for fo, st, t in zip(u["Folder"], u["Figure file"], u["Title"])]
    u["outcome"] = [outcome(p, t, ov) for p, t, ov in zip(u["Panel"], u["Title"], u["Outcome_v6x"])]
    u["kind"] = [kind(fo, st, t, se) for fo, st, t, se in zip(u["Folder"], u["Figure file"], u["Title"], u["Series"])]
    u.loc[u["Panel"].str.contains("destination cells", case=False, na=False), "level"] = "B"
    u["mechanical"] = u["outcome"].isin(MECH) | u["outcome"].str.contains("samedest|otherdest", case=False)
    # anyXL on product cells with the R(g) rule (v6 design, sheets 12.x, and R(g) series of the variants) rises at entry by construction:
    # the entered cells export in g (record v6, T6). Not story.
    anyxl = u["outcome"].str.contains(r"Local firms export \(0/1\)|anyXL", regex=True)
    rg = u["design"].isin(["v6", "v6x"]) | u["Series"].str.match(r"^R\(g\)") | u["Series"].str.contains("R\(g\), aligned", regex=False)
    u["mechanical"] |= anyxl & (u["level"] == "A") & rg
    u["topic"] = u.apply(topic_of, axis=1)
    resid = u["Series"].str.startswith("Not classified")
    u["story"] = (u["cls"].isin(["strong", "moderate"]) & ~u["mechanical"] & (u["kind"] != "placebo") & (u["design"] != "v7pt") & ~resid)
    # a placebo fails when it shows a post pattern, whatever its pre coefficients (a 'pretrend' placebo with two significant post years fails too)
    u["alert_placebo"] = ((u["kind"] == "placebo") & (u["cls"].isin(["strong", "moderate"]) | ((u["cls"] == "pretrend") & (u["n_post_sig"] >= 2)))
                          & ~u["mechanical"] & (u["design"] != "v7pt") & ~resid)

    # a story series whose own placebo (same specification, outcome and group) fails is not story: placebos of sheet 12.5 / 15.4 share the
    # file name of the main estimation; those of 12.1b / 12.3b correspond to 12.1 / 12.3 with the same suffix
    def spec(stem):
        return re.sub(r"^12_([13])b_", lambda m: f"12_{m.group(1)}_", stem)
    bad = {(spec(st), o, str(se)) for st, o, se in u.loc[u["alert_placebo"], ["Figure file", "outcome", "Series"]].itertuples(index=False)}
    bad |= {(spec(st), o, "") for st, o, se in u.loc[u["alert_placebo"] & u["Series"].isin(["", "placebo at g - 3"]),
                                                     ["Figure file", "outcome", "Series"]].itertuples(index=False)}
    u["own_placebo_fails"] = [(spec(st), o, str(se)) in bad or (spec(st), o, "") in bad if k != "placebo" else False
                              for st, o, se, k in zip(u["Figure file"], u["outcome"], u["Series"], u["kind"])]
    u.loc[u["own_placebo_fails"], "story"] = False

    V8.mkdir(parents=True, exist_ok=True)
    for x in V8.iterdir():
        if x.name in ("LEEME_v8.md",):
            continue
        shutil.rmtree(x) if x.is_dir() else x.unlink()
    rows = []
    for (stem, folder), g in u.groupby(["Figure file", "Folder"]):
        src = locate(folder, stem)
        des = g["design"].iloc[0]
        tag = des
        topics = {}
        s = g[g["story"]]
        for t, gg in s.groupby("topic"):
            topics[t] = "A" if (gg["cls"] == "strong").any() else "B"
        # first stage: the mechanical outcomes of the main estimations only (one reference per design and level)
        if re.search(r"(12\.1|12\.3|14\.1|16\.1)$", folder) and re.search(r"_00_", stem) and g["mechanical"].any():
            topics.setdefault("T01", "A")
        if (g["kind"] == "placebo").any():
            verdict = "NO_SE_LEE" if des == "v7pt" else ("PATRON" if g["alert_placebo"].any() else "NULO")
            topics = {"T11": verdict} if (g["kind"] == "placebo").all() else {**topics, "T11": verdict}
        for t, cl in topics.items():
            if src is None:
                continue
            base = V8 / TOPICS[t]
            if des == "v5" and t != "T11":
                base = V8 / "90_diseno_v5_anterior" / TOPICS[t]
            base.mkdir(parents=True, exist_ok=True)
            name = f"{cl}_{tag}_{stem}.png" if t != "T11" else f"{cl}_{tag}_{stem}.png"
            shutil.copy2(src, base / name)
        rows.append({"Figure file": stem, "Folder": folder, "Title": g["Title"].iloc[0], "Design": des, "Level": g["level"].iloc[0],
                     "Topics": "; ".join(f"{TOPICS[t]} ({c})" for t, c in sorted(topics.items())),
                     "Selected": any(t != "T11" for t in topics), "Series strong": int(((g["cls"] == "strong") & g["story"]).sum()),
                     "Series moderate": int(((g["cls"] == "moderate") & g["story"]).sum()), "Series total": len(g),
                     "Placebo alert": bool(g["alert_placebo"].any()), "Source": str(src) if src else "not found"})
    figs = pd.DataFrame(rows)
    unit_cols = ["Figure file", "Folder", "Title", "design", "level", "kind", "Panel", "Series", "outcome", "mechanical", "cls", "sign",
                 "story", "own_placebo_fails", "topic", "mean_post", "b_m3", "b_m2", "b0", "b1", "b2", "pre_max_abs_z", "pre4_sig", "n_post_sig", "alert_placebo"]
    u = u[unit_cols].copy()
    u["topic"] = u["topic"].map(TOPICS)
    summ = (u[u["story"]].groupby(["topic", "design", "outcome", "sign", "cls"]).size().rename("series").reset_index()
            .sort_values(["topic", "design", "series"], ascending=[True, True, False]))
    rule = pd.DataFrame({"Rule": [__doc__]})
    with pd.ExcelWriter(V8 / "v8_event_study_selection.xlsx") as xw:
        rule.to_excel(xw, sheet_name="Rule", index=False)
        summ.to_excel(xw, sheet_name="Story series by topic", index=False)
        figs.sort_values(["Selected", "Series strong"], ascending=False).to_excel(xw, sheet_name="Figures", index=False)
        u.to_excel(xw, sheet_name="Every series", index=False)
    u.to_csv(V8 / "v8_every_series.csv", index=False)
    n_png = sum(1 for _ in V8.rglob("*.png"))
    print(f"series {len(u):,}: " + ", ".join(f"{k} {v:,}" for k, v in u["cls"].value_counts().items()))
    print(f"story series {int(u['story'].sum()):,}; figures {len(figs)}, selected {int(figs['Selected'].sum())}; PNG copies {n_png}; "
          f"placebo alerts {int(figs['Placebo alert'].sum())}; figures without file {int((figs['Source'] == 'not found').sum())}")
    print(figs.groupby("Design")["Selected"].agg(["sum", "count"]).to_string())


if __name__ == "__main__":
    main()
