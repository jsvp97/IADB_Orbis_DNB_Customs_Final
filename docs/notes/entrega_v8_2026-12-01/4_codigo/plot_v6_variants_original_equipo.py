"""Draws, from the long sheet of the v6 workbook (pickle of its new rows), the event-study variants that have no figure
in the v6 delivery. Usage: python plot_v6_variants.py <output folder> <pickle of the new rows of All estimates>."""
import pickle, re, sys, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1]
PKL = sys.argv[2]
H, new = pickle.load(open(PKL, "rb")); ix = {h: i for i, h in enumerate(H)}
KMAP = {"4 or more years before entry (not interpreted)": -4, "3 years before entry": -3, "2 years before entry": -2,
        "Year of entry": 0, "1 year after entry": 1, "2 years after entry": 2,
        "3 years after entry (not interpreted)": 3, "4 or more years after entry (not interpreted)": 4}
SURV = "Share of last year" + chr(39) + "s local exporters that still export"
LAB = {"New local exporters": "New local exporters", "Local firms export (0/1)": "Local firms export (0/1)",
       "ln exports of local firms": "ln exports of local firms", "ln exports of all firms": "ln exports of all firms",
       "Number of local exporters": "Number of local exporters", "ln number of local exporters": "ln number of local exporters",
       "Local exporters that stop exporting": "Local exporters that stop exporting",
       SURV: "Survival of local exporters (share)",
       "Exports of local firms, levels (PPML)": "Exports of local firms, levels (PPML)",
       "Number of MNEs": "First stage: number of MNEs",
       "At least one MNE (0/1)": "First stage: at least one MNE (0/1)"}
PAL = ["#1b4f72", "#c0392b", "#1e8449", "#7d3c98", "#b9770e", "#2e86c1", "#566573", "#d35400", "#117a65"]
EMPTY = []

def series(table, panel_sub, column, fe=None, cl=None, nsel=None):
    """Event-time path. fe / cl filter the FE code and the cluster; nsel = 'max' or 'min' picks, among duplicated rows,
    the estimation with the largest or smallest number of observations (main versus placebo in sheet 12.3)."""
    cand = collections.defaultdict(list)
    for r in new:
        if not str(r[ix["Table"]]).startswith(table): continue
        if panel_sub not in str(r[ix["Panel"]]) or r[ix["Column"]] != column: continue
        if fe is not None and str(r[ix["FE code"]]) != fe: continue
        if cl is not None and str(r[ix["Clustered by"]]) != cl: continue
        k = KMAP.get(r[ix["Regressor"]])
        if k is None or r[ix["Coefficient"]] is None: continue
        cand[k].append((r[ix["Observations"]] or 0, r[ix["Coefficient"]], r[ix["Standard error"]]))
    out = {}
    allN = sorted(set(n for lst in cand.values() for (n, b, se) in lst))
    for k, lst in cand.items():
        if len(lst) > 1 and nsel is None:
            print("WARNING duplicated rows:", table, panel_sub, column, k, len(lst))
        if nsel == "max": lst = [x for x in lst if x[0] == allN[-1]]
        if nsel == "min": lst = [x for x in lst if x[0] == allN[0]] if len(allN) > 1 else []
        if not lst: continue
        n, b, se = sorted(lst)[-1]
        out[k] = (b, se)
    if not out:
        EMPTY.append((table, panel_sub, column, fe, cl, nsel))
    return out

def cohort_series(table, panel_sub, column):
    out = collections.defaultdict(dict)
    for r in new:
        if str(r[ix["Table"]]).startswith(table) and panel_sub in str(r[ix["Panel"]]) and r[ix["Column"]] == column:
            m = re.match(r"T([mp])(\d)_c(\d{4})$", str(r[ix["Regressor"]]))
            if m and r[ix["Coefficient"]] is not None:
                k = int(m.group(2)) * (-1 if m.group(1) == "m" else 1)
                out[m.group(3)][k] = (r[ix["Coefficient"]], r[ix["Standard error"]])
    if not out:
        EMPTY.append((table, panel_sub, column, "cohort"))
    return out

def draw(ax, sers, title, ylabel=None, legend=True, note_zero=True, loc="best"):
    n = len(sers); width = 0.6
    for j, (lab, s) in enumerate(sers):
        off = (j - (n - 1) / 2) * (width / max(n, 1))
        col = PAL[j % len(PAL)]
        first = True
        for k in range(-4, 5):
            if k == -1:
                ax.plot([k + off], [0], marker="o", mfc="white", mec=col, ms=4, ls="none"); continue
            b, se = s.get(k, (None, None))
            zero_by_construction = (b is not None and b == 0 and (se is None or se == 0))
            if b is None or zero_by_construction:
                if (k == -2 and note_zero and s) or zero_by_construction:
                    ax.plot([k + off], [0], marker="s", mfc="white", mec=col, ms=4, ls="none")
                continue
            alpha = 0.35 if k in (-4, 3, 4) else 1.0
            lo = 1.96 * se if se is not None else 0
            ax.errorbar([k + off], [b], yerr=[[lo], [lo]], fmt="o", color=col, ms=4, capsize=2, lw=1, alpha=alpha,
                        label=lab if first else None)
            first = False
    ax.axhline(0, color="gray", lw=0.8, ls="--"); ax.axvline(-0.5, color="gray", lw=0.8, ls="--")
    ax.set_xticks(range(-4, 5)); ax.set_xticklabels(["-4+", "-3", "-2", "-1", "0", "+1", "+2", "+3", "+4+"], fontsize=8)
    ax.set_title(title, fontsize=10); ax.tick_params(axis="y", labelsize=8)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    if ylabel: ax.set_ylabel(ylabel, fontsize=8)
    if legend and n > 1: ax.legend(fontsize=7, frameon=False, loc=loc)

NOTE = ("Stacked difference-in-differences aligned by cohort (round v6), drawn from the workbook. Bars: 95 percent intervals. Base year: -1 (hollow circle). "
        "Lighter tone: -4, +3 and +4 (few cohorts). Hollow square: coefficient not estimated, zero by construction.")
def finish(fig, name, sup, note=NOTE):
    fig.suptitle(sup, fontsize=12)
    fig.text(0.01, 0.005, note, fontsize=7, wrap=True)
    fig.tight_layout(rect=[0, 0.04, 1, 0.93]); fig.savefig(OUT + "/" + name + ".png", dpi=130); plt.close(fig); print("saved", name)

N1 = "N1, product cells (origin x product); "
N6 = "N6, destination cells (origin x destination x product); "

# 1. N1 main: every outcome
grid = [("New local exporters", "main; all", "ols"), ("Number of local exporters", "main; all", "ols"), ("Local exporters that stop exporting", "main; all", "ols"), (SURV, "main; all", "ols"),
        ("ln exports of local firms", "main; all", "ols"), ("ln exports of all firms", "main; all", "ols"), ("Local firms export (0/1)", "main; all", "ols"), ("ln number of local exporters", "main; all", "ols"),
        ("Exports of local firms, levels (PPML)", "main; all", "ppml"), ("New local exporters", "PPML; all", "ppml"), ("Number of local exporters", "PPML; all", "ppml"), ("Number of MNEs", "main; all", "ols")]
fig, axs = plt.subplots(3, 4, figsize=(17, 10))
for ax, (o, pan, est) in zip(axs.ravel(), grid):
    tit = LAB[o] + (" (PPML)" if est == "ppml" and "PPML" not in LAB[o] else "")
    draw(ax, [("", series("12.1 ", N1 + pan, o + ", " + est))], tit, legend=False)
finish(fig, "v6x_fig01_product_all_outcomes", "Origin x product cells: all outcomes (EV2: cell and origin x year; clustered by cell; 324 cells with entry and 576 comparison cells)")

# 2-4. NEWL by FE, rule, sample
main = series("12.1 ", N1 + "main; all", "New local exporters, ols")
def v(tag, col="New local exporters, ols"): return series("12.2", N1 + tag + "; all", col)
sets = [("v6x_fig02_product_NEWL_by_fixed_effects", "New local exporters, product cells: by fixed effects",
         [("EV2: cell + origin x year (main)", main), ("EV3: EV2 + type x year", v("EV3")), ("EV4: EV2 + chapter x year", v("EV4")), ("EV8: EV2 + heading x year", v("EV8")), ("EV9: EV2 + product x year", v("EV9"))]),
        ("v6x_fig03_product_NEWL_by_rule", "New local exporters, product cells: by comparison rule",
         [("R(g): two prior years (main)", main), ("R3(g): three prior years", v("R3")), ("R0: no rule", v("R0")), ("Fixed composition (cohorts 2014-2016)", v("fixed composition"))]),
        ("v6x_fig04_product_NEWL_by_sample", "New local exporters, product cells: by sample and definition",
         [("Main", main), ("Without the 2017 cohort", v("without the 2017 cohort")), ("Without non one-to-one codes", v("without products with hs_n1 = 1")),
          ("Without the top 1 percent of cells", v("without the top 1 percent of cells by local expo")),
          ("Without doubtful cases", v("without doubtful new exporters (NEWL_clean)", "New local exporters without doubtful cases, ols")),
          ("Fixed window", v("fixed window (NEWL_fw)", "New local exporters, fixed window, ols"))])]
for name, sup, sers in sets:
    fig, ax = plt.subplots(figsize=(10.5, 5.6)); draw(ax, sers, "", "Change in the number of new local exporters")
    finish(fig, name, sup)

# 5. forest of Avg02 for the variants
rowsF = []
mrow = [r for r in new if str(r[ix["Table"]]).startswith("12.1 ") and (N1 + "main; all") in str(r[ix["Panel"]])
        and r[ix["Column"]] == "New local exporters, ols" and r[ix["Regressor"]] == "Avg02"]
if mrow: rowsF.append(("Main (EV2, R(g))", mrow[0][ix["Coefficient"]], mrow[0][ix["Standard error"]]))
for r in new:
    if str(r[ix["Table"]]).startswith("12.2") and r[ix["Regressor"]] == "Avg02" and str(r[ix["Column"]]).startswith("New local exporters"):
        parts = str(r[ix["Panel"]]).split("; ")
        tag = parts[1] if len(parts) > 1 else parts[0]
        if tag == "EV3": tag = "EV3 (+ type x year)"
        if tag == "EV4": tag = "EV4 (+ HS chapter x year)"
        if tag == "EV8": tag = "EV8 (+ HS4 heading x year)"
        if tag == "EV9": tag = "EV9 (+ HS6 product x year)"
        if tag == "PPML": tag = "PPML (log points)"
        if r[ix["Coefficient"]] is not None and r[ix["Standard error"]] is not None:
            rowsF.append((tag[:50], r[ix["Coefficient"]], r[ix["Standard error"]]))
fig, ax = plt.subplots(figsize=(9, 8.5))
ys = list(range(len(rowsF)))[::-1]
for y, (lab, b, se) in zip(ys, rowsF):
    col = PAL[1] if (b - 1.96 * se) <= 0 else PAL[0]
    ax.errorbar([b], [y], xerr=[[1.96 * se], [1.96 * se]], fmt="o", color=col, ms=4, capsize=2, lw=1)
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in rowsF], fontsize=8); ax.axvline(0, color="gray", lw=0.8, ls="--")
if rowsF: ax.axvline(rowsF[0][1], color=PAL[0], lw=0.6, ls=":")
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.set_xlabel("Average of years 0 to +2", fontsize=9)
finish(fig, "v6x_fig05_product_NEWL_robustness_average", "New local exporters, product cells: average 0 to +2 in all the variants\n(red: the 95 percent interval includes zero)",
       "Each row changes one thing with respect to the main estimation. Bars: 95 percent intervals. Sheet 12.2. Labels as in the workbook.")
print("forest rows:", len(rowsF))

# 6. by cohort, product cells
SHORT = ["New local exporters", "ln number of local exporters", "ln exports of local firms", "ln exports of all firms", "Local firms export (0/1)"]
fig, axs = plt.subplots(2, 3, figsize=(14, 7.6))
for ax, o in zip(axs.ravel(), SHORT):
    cs = cohort_series("12.1b", N1 + "main; all", o + ", ols")
    draw(ax, [("cohort " + g, cs[g]) for g in sorted(cs)], LAB[o], note_zero=False)
axs.ravel()[-1].axis("off")
finish(fig, "v6x_fig06_product_by_cohort", "Origin x product cells: by entry cohort (one estimation with treatment x year x cohort)")

# 7. destination panels (main = estimation with the largest N; the smallest one is the placebo)
pans = [("A. All events, EV3", "main; all", "max"), ("B. All events, EV6 (+ origin x product x year)", "panel B, EV6; all", None),
        ("C. MNE new in the product, pure controls, EV3", "panel C, event (i), pure controls, EV3; all", None),
        ("D. Expansion of destinations, EV6", "panel D, event (ii), all controls, EV6; all", None)]
fig, axs = plt.subplots(2, 3, figsize=(14.5, 8))
for ax, o in zip(axs.ravel(), SHORT):
    draw(ax, [(lab, series("12.3 ", N6 + p, o + ", ols", nsel=ns)) for lab, p, ns in pans], LAB[o], legend=(o == "New local exporters"))
axs.ravel()[-1].axis("off")
finish(fig, "v6x_fig07_destination_panels_A_to_D", "Origin x destination x product cells: the four panels (two-way cluster: origin-destination pair and origin x product cell)")

# 8-12. heterogeneity paths by group, product cells (EV2, clustered by cell)
cuts = [("high_PCI6", ["High", "Low"], "Complexity at six digits"), ("rauch_bin_con", ["Differentiated", "Not differentiated"], "Rauch, binary"),
        ("rauch_full_con", ["Differentiated", "Homogeneous", "Reference priced"], "Rauch, three classes"),
        ("type", ["Field crops", "Horticultural and plantation crops", "Livestock and fisheries", "Other processed food and beverages"], "Type of production"),
        ("ent_big", ["ent_big=0", "ent_big=1"], "Size of the entrant group"), ("ent_incumbent", ["ent_incumbent=0", "ent_incumbent=1"], "Entrant already exported from the origin")]
GLAB = {"High": "High", "Low": "Low", "Differentiated": "Differentiated", "Not differentiated": "Not differentiated", "Homogeneous": "Homogeneous",
        "Reference priced": "Reference priced", "Field crops": "Field crops", "Horticultural and plantation crops": "Horticultural and plantation",
        "Livestock and fisheries": "Livestock and fisheries", "Other processed food and beverages": "Other processed",
        "ent_big=0": "Small group", "ent_big=1": "Large group", "ent_incumbent=0": "New in the origin", "ent_incumbent=1": "Already exported"}
for num, o, short in [(8, "New local exporters", "NEWL"), (9, "Local firms export (0/1)", "anyXL"), (10, "ln exports of all firms", "lnX"),
                      (11, "Number of MNEs", "first_stage_N"), (12, "At least one MNE (0/1)", "first_stage_D")]:
    fig, axs = plt.subplots(2, 3, figsize=(15, 8.2)); any_data = False
    for ax, (cut, groups, lab) in zip(axs.ravel(), cuts):
        sers = [(GLAB[g], series("12.5", N1 + cut + "; " + g, o + ", ols", fe="EV2", cl="CL-op")) for g in groups]
        sers = [(l, s) for l, s in sers if s]
        if sers: any_data = True
        else: ax.text(0.5, 0.5, "not estimated", transform=ax.transAxes, ha="center", fontsize=9, color="gray")
        draw(ax, sers, lab)
    if any_data:
        finish(fig, "v6x_fig%02d_product_by_group_%s" % (num, short),
               "Origin x product cells, by group: " + LAB[o] + " (EV2, clustered by cell; one estimation per cut)")
    else:
        plt.close(fig); print("NO DATA for", o)

# 13. leave one origin out
fig, axs = plt.subplots(3, 3, figsize=(13, 9.5))
for ax, o in zip(axs.ravel(), ["ARG", "CHL", "COL", "CRI", "DOM", "PER", "PRY", "SLV", "URY"]):
    draw(ax, [("Main", main), ("Without " + o, v("without " + o))], "Without " + o, legend=(o == "ARG"))
finish(fig, "v6x_fig13_product_NEWL_without_each_origin", "New local exporters, product cells: leaving out one origin at a time")

# 14. inference and estimator
fig, axs = plt.subplots(1, 2, figsize=(13, 5.2))
draw(axs[0], [("Clustered by cell (main)", main), ("Clustered by HS6 product", v("cluster HS6 product")), ("Clustered by entrant group", v("cluster entrant group"))],
     "OLS: three ways of clustering")
draw(axs[1], [("PPML", v("PPML", "New local exporters, ppml"))], "PPML (coefficients in log points)", legend=False)
finish(fig, "v6x_fig14_product_NEWL_inference_and_ppml", "New local exporters, product cells: inference and estimator")

# 15. destination cells by cohort
fig, axs = plt.subplots(2, 3, figsize=(14, 7.6)); got = False
for ax, o in zip(axs.ravel(), SHORT):
    cs = cohort_series("12.3 ", N6 + "main; all", o + ", ols")
    if cs: got = True
    draw(ax, [("cohort " + g, cs[g]) for g in sorted(cs)], LAB[o], note_zero=False)
axs.ravel()[-1].axis("off")
if got: finish(fig, "v6x_fig15_destination_by_cohort", "Origin x destination x product cells: by entry cohort (panel A, EV3)")
else: plt.close(fig); print("NO cohort data in 12.3 main")

# 16. placebo against the real event, both levels
PL = ["New local exporters", "Local firms export (0/1)", "ln exports of local firms", "ln number of local exporters"]
fig, axs = plt.subplots(2, 4, figsize=(17, 7.6))
for ax, o in zip(axs[0], PL):
    draw(ax, [("Real event", series("12.1 ", N1 + "main; all", o + ", ols")), ("Placebo (event in g - 3)", series("12.1b", N1 + "main; all", o + ", ols"))],
         "Product: " + LAB[o], legend=(o == PL[0]))
for ax, o in zip(axs[1], PL):
    draw(ax, [("Real event", series("12.3 ", N6 + "main; all", o + ", ols", nsel="max")), ("Placebo (event in g - 3)", series("12.3 ", N6 + "main; all", o + ", ols", nsel="min"))],
         "Destination: " + LAB[o], legend=False)
finish(fig, "v6x_fig16_placebo_against_real_event", "Placebo with the event moved three years earlier (cohorts 2017 and 2018, only years before entry) against the real event",
       "Top: origin x product cells (EV2). Bottom: origin x destination x product cells (EV3). In sheet 12.3 the placebo is stored with the same label as the main estimation; "
       "it is identified by the number of observations. Bars: 95 percent intervals.")

# 17-19. heterogeneity in destination cells (panel C version; stored in sheet 12.5 under the product-cell label)
for num, o, short in [(17, "New local exporters", "NEWL"), (18, "Local firms export (0/1)", "anyXL"), (19, "ln exports of all firms", "lnX")]:
    fig, axs = plt.subplots(2, 2, figsize=(12, 8.2)); any_data = False
    for ax, (cut, groups, lab) in zip(axs.ravel(), cuts[:4]):
        sers = [(GLAB[g], series("12.5", N1 + cut + "; " + g, o + ", ols", fe="EV3", cl="CL-B")) for g in groups]
        sers = [(l, s) for l, s in sers if s]
        if sers: any_data = True
        draw(ax, sers, lab)
    if any_data:
        finish(fig, "v6x_fig%02d_destination_by_group_%s" % (num, short),
               "Origin x destination x product cells (panel C version), by group: " + LAB[o])
    else:
        plt.close(fig); print("NO DATA for", o)

print("EMPTY series:", len(EMPTY))
for e in EMPTY: print("   ", e)
