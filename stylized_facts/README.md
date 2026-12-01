# `stylized_facts/` — the pipeline behind *Stylized Facts on Multinational Firms and Trade* (v. 2026-07-29)

Code by **Ignacio Marra de Artiñano** (with Gabriel Scattolo, Sebastián Velásquez, Christian
Volpe). Received 2026-09-03 as `codigos Ignacio/` and moved here **byte-for-byte** (only
the folder names changed: `0_Code` → `stata/`, `0_Code_Python` → `python/`, `Old/` →
`_old/`, scratch files into `_old/`). Nothing in it has been edited; it still points at
Ignacio's machine (`D:\MNEs_Trade`) — see the last section before running anything.

The document it produces: `../docs/stylized_facts_document/Multinational_Firms_and_Trade_2026-07-29.pdf`.
Its LaTeX source lives in Ignacio's Overleaf project *Multinational Firms and Trade*
(`Stylized_Facts/` subfolder; `New_SFs_Analysis/` for the network-facts memo). Not local.

## 1. Two generations of code

| Generation | Where | Role today |
|---|---|---|
| **Stata, May 2026** — `stata/00_master.do`, `01_setup.do`, `10_part0_build.do`, `20_part1_determinants.do`, `30_part2_effects.do`, `40_part3_summary.do` | fork of Sebastián's `MNE_Trade_Analysis_corrected.do` (April 2026; the original is in `stata/_old/`), split into modules. `10_part0_build.do` builds the same cubes as `src/06` Part 0 (`collapsed_{oy,ody,opy,odpy}`, `firm_level_data(_full)`, `firm_year_level`, `firm_dest_year_level`). | **Reference for cube definitions**; not what produced the July document's exhibits. `_sf1_build_and_run.do` and `_sf_explore_dest.do` are the first SF1 / destination explorations, later rewritten in Python. |
| **Python, June–August 2026** — `python/*.py` | everything in the July-2026 PDF. pandas + pyarrow chunked reads of a **parquet** copy of the base, pyfixest for every regression, matplotlib figures, LaTeX fragments written directly (helpers in `_common.py`). | **The live pipeline.** Extend here. |

`_common.py` holds: the path block (§4 below), palette (foreign = navy `#1f3864`, domestic =
light gray `#bfbfbf`), `parquet_chunks()`, `save_figure()` (pdf+png+eps + Overleaf mirror),
LaTeX table writers, `ols_robust()`. `EXCLUDED_ORIGINS = ("ECU",)`.

## 2. Exhibit → script → cache map (the July-2026 document)

| Exhibit in the PDF | Script | Cache it reads (all in Ignacio's `1_Input\Intermediate\`) | Output name |
|---|---|---|---|
| **Fact 1** — Fig. 1 MNE share of export value by origin, foreign vs domestic | `sf1_origin.py` | `sf1_origin_value.dta` (origin×year value cache built by `stata/_sf1_build_and_run.do`) | `fig_sf1_stacked_origin`, `fig_sf1_hbar_*`, `tab_sf1_share_by_country*`, `reg_sf1_*` |
| Table A.3 — origin-year panel, share on ln GDPpc | `sf1_origin.py` | same + `Gravity_V202211.dta` | `reg_sf1_{total,ext,dom}` |
| **Fact 2** — Fig. 2 share by PCI quintile; Fig. 3 by Lall technology category (4 buckets) | `sf3_products.py` | `opy_value_cache.parquet` (origin×HS6×year; built by `sf_explore_products.py`) + `product_characteristics_hs6_2002_adj.dta`, `lall2000_hs2007.dta`, `UNCTAD RHCI…`, `ALP_IPC…`, `RCA_WITS_orig_year.dta` | `fig_sf3_pci_quintile`, `fig_sf3_lall4`; appendix `fig_sf3_{sigma,upstream,quality,rhci}_quintile`, `fig_sf3_lall5`, `fig_sf3_hs_section_<def>`, `fig_sf3_ipc1_<def>`, `fig_sf3_top15_hs2_<def>`, `tab_sf3_*`, `reg_sf3_{total,ext,dom}` |
| Tables A.4, A.5 — ODPY regressions on PCI/upstreamness and Lall dummies | `sf3_odpy_regressions.py` | `odpy_value_cache.parquet` (origin×dest×HS6×year, built in the script from the base) | `reg_sf3_odpy_pci`, `reg_sf3_odpy_lall` |
| **Fact 3** — Fig. 4 foreign-MNE value by parent country, top 15 + Other | `sf2_mne_origin.py` | `sf2_mne_origin_value.parquet` (parent-level value; built from the base) | `fig_sf2_mne_origin` |
| **Fact 4** — Fig. 5 value and parent counts by global affiliate-network size; Table A.6 parent-level regression | `sf6_mne_groups.py` | `nsf_parent.parquet` (from `nsf_prep.py`) + `network_size_by_parent.parquet` (from `build_network_size.py`, which reads the affiliate-level Orbis∪D&B merge) | `fig_sf6_network`, `reg_sf6_network` |
| Fig. 6 product HHI: naive vs grouped by parent | `sf6_mne_groups.py` | `nsf_hs_conc.parquet` (from `nsf_product_conc.py`) | `fig_sf6_hhi` |
| **Fact 5** — Table 1 (intensive/extensive margins, Panels A/B), Table A.7 (value share) | `sf4_presence.py` | `sf4_fdpy.parquet` (firm×origin×dest×HS6×year) | `reg_sf4_main`, `reg_sf4_shares` |
| **Fact 6** — Table 2 distance × MNE × presence; A.8 foreign/domestic; A.9 HQ vs affiliate | `sf5_distance.py` | `sf5_{odpy,opy,ody}.parquet`, `sf4_aff_pairs_matched.parquet` (affiliate presence per (group id, dest)), `intermediate_mne_presence.parquet`, gravity | `reg_sf5_distance`, `reg_sf5_appendix_fordom`, `reg_sf5_appendix_hqaff` |
| (parked) concentration regressions OPY/ODY | `sf6_concentration.py` | `sf6_{opy,ody}.parquet` | `reg_sf6_main`, `reg_sf6_ody*`, `reg_sf6_measures` |
| (memo `New_SFs_Analysis`) network size, cross-country shared parents, Lorenz, product leaders | `nsf_figs.py`, `nsf_lorenz.py`, `nsf_product_leaders.py` | `nsf_*.parquet` | `Graphs/NewSFs/*` |
| (exploration, May 2026) destination cuts, product cuts, per-definition, heat maps origin × destination category | `sf_explore_dest.py`, `sf_explore_dest_by_origin.py`, `sf_explore_products.py`, `sf_explore_products_perdef_quintile.py`, `sf_explore_perdef.py`, `sf_explore_by_def.py` | `ody_value_cache.parquet`, `opy_value_cache.parquet` | `Graphs/Exploration_*` |

Definitions used everywhere here (post-2026-05-23 convention): matched = `_merge_DNB_Orbis == 3`;
`dom` = matched & `iso3_parent == country_orig`; **`ext` = matched − dom** (unknown-parent
firms count as foreign); ECU excluded. Fig. 4 additionally drops unknown-parent firms
(≈ half of foreign-MNE value; stated in its note). This differs from `src/05–14` — see
`../CLAUDE.md` §3.

## 3. Where Volpe's new items plug in (pointer; the plan is `../docs/WORKPLAN_working_paper.md`)

| Item | Plug into | Because |
|---|---|---|
| 1a Figures 1–3 by main parent country | `sf1_origin.py`, `sf3_products.py` | they already draw foreign/domestic bars per origin / per product bucket; they need a cache carrying `iso3_parent` (new cube, workplan §0) |
| 1b more complexity measures for Fig. 2 (σ from Fontagné–Guimbard–Orefice 2022) | `sf3_products.py` merge block (product characteristics, ~lines 90–110) and the `CHARS` list; `stata/10_part0_build.do` §0.5 for the Stata cube | `sigma` (Broda–Weinstein) is already there as an appendix quintile figure — FGO is one more column |
| 1c/1d parent × destination tables and heat map | new script (Python) reading `output/tables/mne_export_destination_cube.dta`; heat-map code to reuse: `sf_explore_dest_by_origin.py` | the cube already exists |
| 1e HQ vs affiliates; MNE counts | `sf5_distance.py` (`g_hq`, `g_aff` groups → Table A.9; promote to main text), `sf4_presence.py` (add counts of HQ-present vs affiliate-present MNEs as regressors) | the HQ/affiliate flags are built at lines 105–176 of `sf5_distance.py` |
| 1f HS6-level shares with descriptions | `sf3_products.py` (`fig_sf3_top15_hs2_<def>` is HS2 — add an HS6 table) + descriptions from `data/raw/JobID-46_Concordance_H3_to_H2.CSV` | |
| 2 agro version | add a `SECTOR` filter to `_common.py` (HS2 01–24) applied inside every chunked read, and a parallel output tree `Graphs/<sector>/…` | every script filters at read time, so one switch does it |

## 3b. The working-paper extensions (`wp_*.py`, added 2026-09-07) — RUN on this machine

New files only; Ignacio's scripts are untouched. They import his `_common.py` (palette,
`save_figure`, `stars`, table writers) and `../../config/paths.py`, and read ONE cache:

```
src/15_wp_extract_fdpy.do      Stata, 1 pass over the 20.6 GB base (41 s read) ->
                               data/intermediate/wp/fdpy_base.dta   5,454,758 firm x dest x HS6 x year rows
python/wp_common.py            paths, CONVENTION switch ("sf" = document / "src"), sector & region maps,
                               HS6 classification table (PCI, σ BW, σ FGO, BEC, SITC, NAICS, Lall, inputs),
                               parent cube  data/intermediate/wp/odpy_parent_cube.parquet
                               (origin x dest x HS6 x year x iso3_parent x m_dnb x m_fr; value, n_firms, n_groups,
                                HQ-in-destination and affiliate-in-destination sub-sums), helpers
python/wp1a_figures_by_parent.py     item 1a  Figures 1–4 with the foreign bar split by parent country (top-10 parents; 5 scopes)
python/wp1b_complexity_variants.py   item 1b  Figure 2 for PCI, |σ| FGO 2022, σ BW, upstreamness, ladder, RHCI, Rauch, BEC + A.4 ladder with FGO
python/wp1cd_parent_destination.py   items 1c/1d  parent x destination two-way tables (value, row %, col %; region and country) + heat maps
python/wp1e_hq_affiliates.py         item 1e  presence through HQ vs through another affiliate; counts by type; groups vs affiliates; distance regressions
python/wp1f_hs6_products.py          item 1f  HS6 tables with descriptions, top-20 stacked figures, distribution and Lorenz
python/wp2_agro_sectors.py           item 2   four-sector comparison (incl. Rest); sub-classifications for every sector (HS section, BEC end use, BEC categories, SITC, NAICS, Lall; agro inputs)
python/wp3_usa_destinations.py       rev. 6   the destination side of Fact 3: who carries the exports that reach the USA / China / EU-27 (by origin, by sector);
                                     what US-parent MNEs ship home (HS6); US-parent share origin x sector; home share by parent x sector;
                                     Facts 5 and 6 in one four-column table each (read from wp1e's fragments -- run after 1e)
python/wp_run_all.py                 runner:  python wp_run_all.py [cube 0 1a 1b 1cd 1e 1f 2 3]
                                     rev. 7 (2026-09-21): dollar values are annual averages (value_yr columns from mne_flags), BEC in three
                                     classes (rebuild the classification cache with build_classifications(force=True)), OECD split,
                                     separate-measure ladder, parent x parent-destination table, consolidated (tax-haven) home shares
python/wp_paper_sample.py            the data section's sample tables (tab_paper_sample, tab_paper_sample_counts):
                                     coverage by origin and the sample in figures. `python wp_paper_sample.py`
                                     writes them for scopes `all` and `agro`; used by WP_paper and WP_paperagro
python/wp_build_overleaf.py          assembles SIX Overleaf projects (output/wp/overleaf_WP_{total,sectors,countries,
                                     draft,paper,paperagro}/), compiles each with pdflatex and zips them; PDFs copied to docs/.
                                     `paper`     = the working paper (intro + data written out, [Main text] exhibits in
                                                   fact order, [Appendix] ones in the appendix, the rest stated only;
                                                   the US story is the through-line)
                                     `paperagro` = the agriculture-only companion (HS 01-24, region-wide). NO US section,
                                                   no three-share / to-USA / US-home-products exhibits; parent x
                                                   destination tables moved to the appendix. Keep it that way.
python/wp_agro_paper.py             exhibits for the restructured agriculture paper (2026-10-01): coverage by country, sample
                                     summary in annual averages, exporters by type of owner, exports by owner 2012-2018,
                                     destination regions, Figure 1 with a LAC9 bar, parent countries split into regular
                                     countries and tax havens -> output/wp/agro/{Graphs,Tables}/*agp*
python/wp_common.legend_below        every saved figure gets its legend under the plot, centred, in the fewest rows that fit
                                     (2026-10-01); set fig._keep_legend = True to opt out. WP_SCOPES=agro limits the scope loops.
python/wp_agro_paper_regs.py        2026-10-13 regressions of the agro paper (WP_YEARS=2012-2018): Table 4 with origin x product x year +
                                    destination x product x year FE; MNE share as dependent variable; distance with firm FE and stricter
                                    sets (Panel B: non-MNE firms x any MNE in the market); distance by presence with the same columns
python/wp_agro_croptype.py          2026-10-13 agro products by type of production (field crops / horticultural and plantation crops /
                                    livestock and fisheries / other processed), FAO ICC groups by HS heading; table + figure
python/wp_agro_capital.py           2026-11-02 capital intensity of agro HS6 products: USDA Census of Agriculture 2017 (machinery per
                                    hired worker by NAICS farm type) and NBER-CES (equipment per employee, NAICS 311/312, 2012-18);
                                    high/low within each stage -> data/intermediate/wp/hs6_capital_intensity.{parquet,csv}
python/wp_agro_classification.py    2026-11-03 one table with the classifications of the 860 agro HS 2017 products (FAO type of
                                    production, census farm types or NBER industries, capital per worker, high/low, type x
                                    capital, FAO vs census consistency), with two links from HS to NAICS: the UNSD tables
                                    (HS 2017 -> CPC 2.1 -> ISIC Rev.4 -> NAICS 2017, data/raw/unsd) and the Census concordance
                                    (HS6_to_NAICS_2017, broken keys dropped). WP_NAICS picks the one for the note (default unsd).
                                    -> data/intermediate/wp/hs6_agro_classification.parquet and
                                    docs/notes/WP_paperagro_product_classification.xlsx. Fact 5 under both links is the sheet Regressions, both links of
                                    the master workbook, after `WP_NAICS=census ... wp_agro_note_v3.py alt`.
python/wp_agro_note_v3.py           2026-11-02 every exhibit of WP_paperagro/Note_v3.tex (tables/v3/) with fixed effects added
                                    progressively, plus the master workbook docs/notes/WP_paperagro_v3_master_estimates.xlsx.
                                    2026-11-03: every table runs its full FE progression (303 regressions); the workbook is laid
                                    out like outreg2 (sheet "All regressions", one sheet per note table "Table 5" ... "Table A.2",
                                    "Long format", "Notes"); numbers and titles are read from the compiled note
                                    (output/wp_2012_2018/agro/v3/build/Note_v3.aux). Regressions are pickled in
                                    output/wp_2012_2018/agro/v3/v3_regressions.pkl; `python wp_agro_note_v3.py workbook` rebuilds
                                    the workbook without re-estimating.
                                    2026-11-03 (evening) rewrite: one grid of eleven FE specifications for every table
                                    (GRID), by-country parts for every fact, the third classification, the 2018 figures as
                                    pgfplots code, and Note_v3.tex flattened from docs/notes/Note_v3_source.tex
                                    (`... wp_agro_note_v3.py flatten`). `... replay` rebuilds every table from the pickle.
                                    2026-11-03 (night): product codes are HS 2017 (WP_HS17=1), all descriptive exhibits on 2018,
                                    the workbook shows only the grid columns that apply to each table (cells 1-6, cells within one
                                    origin 1-5, firms 1-11), and "Absorbed by the FE" where a regressor is left out.
python/wp_agro_v4_data.py           2026-11-23 data of the v4 round (especificaciones_estimaciones_v4_2026-11-17.md, in the repo root):
                                    data/intermediate/wp/v4/ classes.parquet (every product group of spec 0.3: type, stage, capital
                                    per worker, high_mean = aggregate ratio of the stage, high_median, export weighted quintiles,
                                    Rauch conservative and liberal, BEC end use, inputs), odpy and opy cells (real destinations only),
                                    sector.parquet (firm rows of all products, for E1), and the event panels event_op / event_odp
                                    (.parquet and .dta for Stata).
python/wp_agro_v4_est.py            2026-11-23 E1 to E5 and E7 (590 regressions, FE codes FE1 to FE6, singletons counted) ->
                                    output/wp_2012_2018/agro/v4/v4_regs_*.pkl, v4_desc_*.pkl.
stata/wp_agro_v4_event.do           2026-11-23 E6: entry of the first MNE, cells A (origin x product) and B (origin x destination x
                                    product), 6 outcomes (ln of positive values only, no ln(1+x) or asinh), TWFE (reghdfe), Callaway and Sant'Anna (csdid 2.0.3, not yet treated),
                                    Sun and Abraham (eventstudyinteract), PPML (ppmlhdfe); heterogeneity, placebo, no exit, balanced.
                                    Run: StataMP-64.exe /e do wp_agro_v4_event.do A (or B); -> v4_event_A.dta, v4_event_B.dta.
stata/wp_agro_v4_ppml.do            2026-11-23 E2e PPML with FE4 (pyfixest's fepois does not converge on these FE) -> v4_ppml.dta.
python/wp_agro_v4_workbook.py       2026-11-23 docs/notes/WP_paperagro_v4_master_estimates.xlsx: one sheet per table E1a ... E7c in
                                    the v3 layout, red = printed in the paper (output/.../v4/v4_shown.json), Long format,
                                    Classifications, Samples, Notes.
python/wp_agro_v4_paper.py          2026-11-23 exhibits of Note_v4.tex (tables/v4/): `desc` (2018 descriptives, reusing the v3 code
                                    on real destinations, sector context, parent concentration with registration jurisdictions apart,
                                    group concentration), `regs` (wp_agro_v4_exhibits.py: baseline, capital intensity, heterogeneity,
                                    location, event studies, appendix tables), `flatten` (Note_v4.tex from docs/notes/Note_v4_source.tex).
                                    Order: v4_data, v4_est, Stata event and ppml do-files, v4_paper desc, regs, workbook, flatten.
python/wp_agro_v5_data.py           2026-11-24 round v5 (especificaciones_estimaciones_v5_2026-11-24.md): classes_v5.parquet with the
                                    source group of KL_p (22 farm types, 26 industries), the threshold ladder of E9a, terciles and
                                    quartiles within stage, pooled thresholds (E9c), degree of processing (E10c).
python/wp_agro_v5_data2.py          2026-11-24 PCI (Atlas HS92 headings, E10a), alternative US measures by group (E9d), country check
                                    against FAOSTAT and USDA ERS (E9e). Downloads in data/raw/external/v5_downloads/ (not in git).
python/wp_agro_v5_est.py (+ est2)   2026-11-24 E12.1 (location by stage), E9a, E9b, E9c, E9d, E9e, E10a, E10c, E10d (E10b waits for
                                    Rauch's SITC file) -> output/wp_2012_2018/agro/v5/v5_regs_<step>.pkl.
python/wp_agro_v5_events.py         2026-11-24 E11 panels ev5_A / ev5_B / ev5_Bentry: outcomes of the three steps (new and exiting
                                    local exporters, survival, new destinations, information-spillover splits) and every treatment
                                    definition (g_v4, g_nc, g_ps same condition with pseudo t0, g_bal, g_pre3, g_for, g_dom, g_s10,
                                    g_s25, g_pers, g_be).
stata/wp_agro_v5_event.do           2026-11-24 E11: blocks std (TWFE, CS not yet and never, SA, BJS, dCDH x samples), fe (EV1-EV5,
                                    EV2-T, EV2-TF, stacked, FHS), treat, het, add (stacked, jwdid PPML, honestdid), spill, placebo.
                                    Run: StataMP-64.exe /e do wp_agro_v5_event.do <A|B|E> <block>, each in its own folder.
python/wp_agro_v5_match.py          2026-11-24 E11b (ix): stacked event study with CEM matched controls.
python/wp_agro_v5_workbook.py       2026-11-24 docs/notes/WP_paperagro_v5_master_estimates.xlsx (v4 sheets + maps, E9-E12 tables, E11
                                    sheets, figdata, D1-D4) and the figures in docs/notes/figures_v5. All labels in words come from
                                    python/wp_agro_v5_labels.py (FE codes, samples, estimators, outcomes, cut-offs).
python/wp_agro_v6_answers.py        2026-11-27 round v6 (especificaciones_estimaciones_v6_2026-11-25.md): answers to the 16 questions (V6-01).
python/wp_agro_v6_data.py           2026-11-27 PCI6/PCI4/ubiquity from the OEC in HS 2017, PCI6_hs12, binary Rauch, hs_n1 (V6-03, V6-04).
python/wp_agro_v6_events.py         2026-11-27 panels A/B/H, cohort-aligned stacks, placebo stacks, universe table, new-exporter flags.
stata/wp_agro_v6_event.do           2026-11-27 aligned stacked event studies: blocks main, cohort, placebo, chk, fe, het, hetplc, bridge.
python/wp_agro_v6_est.py            2026-11-27 regressions V6-05 to V6-09 (two-way clusters, permutation p) and P2 of the bridge.
python/wp_agro_v6_workbook.py       2026-11-27 docs/notes/WP_paperagro_v6_master_estimates.xlsx (v5 workbook + corrections + 10.1-12.7)
python/wp_agro_delivery.py           2026-11-28 builds docs/notes/entrega_v6_2026-11-28/ (LEEME, workbook, record, figures, code of v4-v6 in run order) and its zip.
python/wp_agro_v7_hs07.py            2026-11-30 round v7: check of the HS revision by origin and year and the map to HS 2007 (V7-00 A).
python/wp_agro_v7_classes.py         2026-11-30 classifications in HS 2007, one row per code (V7-00 B); to_hs07() rule.
python/wp_agro_v7_events.py          2026-11-30 R+(g), NEWL_h, NEWL_inc/newp, destination groups, ring, NEWL parts, second/last MNE stacks, R0 panel.
stata/wp_agro_v7_event.do            2026-11-30 event studies of v7 (A: rpmain rpcohort rpchk rpplc newlh het7 hetplc7 ring decomp second last; B: dmain dfe dgrp dE rpplc rpcohort het7 hetplc7 var). Optional third argument lt | pt (2026-12-01): cell x stack linear trend over the full window or fitted on untreated years and subtracted; writes ev7_<level>_<block>_<trend>.dta.
python/wp_agro_v7_est.py             2026-11-30 regressions of v7: c4 race4 loc4 cap ladder dest tier2 basecmp infer.
python/wp_agro_v7_workbook.py        2026-12-01 docs/notes/WP_paperagro_v7_master_estimates.xlsx (v5+v6 builders on HS 2007 + v7 sheets) and docs/notes/figures_v7/.
                                     All v4-v7 scripts run on the HS 2007 base with WP_HS07=1 (wp_common switch; V7-01 corrections only in that mode).
                                    and docs/notes/figures_v6. Record: docs/notes/RESULTS_v6_2026-11-27.md.
python/wp_agro_refresh_overleaf.py  re-copies every exhibit the hand-edited WP_paperagro/main.tex uses from a wp output
                                     folder (default output/wp_2012_2018/agro), relabelled; never touches main.tex.
                                     Year window for any wp_* script: set WP_YEARS=2012-2018 (wp_common.YEAR_WINDOW;
                                     outputs go to output/wp_2012_2018/).
python/wp_export_overleaf.py         copies each build into an editable Overleaf project, docs/overleaf_projects/WP_<name>/
                                     (main.tex with one line per float element and a "% ----" title comment;
                                     figures/<scope>/, tables/<scope>/, only the files used) + WP_<name>.zip.
                                     Same PDF as the build. Refuses to overwrite a hand-edited folder without --force.
```

Outputs: `output/wp/<scope>/{Graphs,Tables,Regressions}/` with scope ∈ {all, agro, mining,
manufacturing, rest, sectors}; the exhibit list with the headline numbers is
`output/wp/README_WP_OUTPUTS.md` (also copied to `docs/WP_RESULTS_2026-09-07.md`).
Console logs: `output/logs/wp_*.log`.

## 4. Running Ignacio's own scripts on this machine (not done; the wp_* scripts do not need it)

Ignacio's environment: Python 3.14, parquet copies of the base and of the Orbis∪D&B merge
in `D:\MNEs_Trade\1_Input\Sebastian_Orbis_DNB_Customs\`, caches in
`D:\MNEs_Trade\1_Input\Intermediate\`, outputs in `D:\MNEs_Trade\2_Output\`, Overleaf
mirror in his Dropbox. **None of that exists here.** What exists here: the base as `.dta`
(20.6 GB), the small inputs in `../data/raw/`, Python 3.10 with pandas/pyarrow/pyfixest,
Stata 18.

To run the Python pipeline here you need, in order:

1. **Paths.** In `python/_common.py` replace the block `ROOT … OVERLEAF_SF` (lines ~22–45)
   so that `ROOT`/`INT`/`OUTPUT` point inside this repo and `PRODUCT`, `GRAVITY`,
   `COUNTRY` point at `../data/raw/` (flat — Ignacio had them in subfolders). The
   constants to use are in `../config/paths.py`. Set `OVERLEAF` to a local folder or make
   `save_figure(..., overleaf_dir=None)`.
2. **The base.** Either (a) convert the `.dta` once to parquet with pyreadstat →
   pyarrow (chunked; ~1–2 h; ~5 GB on disk) and keep `BASE_FILE` pointing at it, or
   (b) swap `parquet_chunks()` for a `pyreadstat.read_file_in_chunks(pyreadstat.read_dta,
   path, chunksize=1_000_000, usecols=cols)` generator (that is what the June version did;
   see `python/_old/Code_20260701_134403.zip`). Option (a) is the right one if more than
   two scripts will run.
3. **Caches.** Every `sf*.py` rebuilds its cache when the file is missing, so the first run
   of each is the slow one (a full pass over the base). Order that avoids duplicate passes:
   `sf_explore_products.py` (→ `opy_value_cache`) → `sf_explore_dest.py` (→
   `ody_value_cache`) → `sf3_odpy_regressions.py` (→ `odpy_value_cache`) →
   `sf2_mne_origin.py` → `sf4_presence.py` (→ `sf4_fdpy`) → `sf5_distance.py` →
   `build_network_size.py` + `nsf_prep.py` + `nsf_product_conc.py` → `sf6_mne_groups.py`.
   `sf1_origin.py` reads a Stata-built cache (`sf1_origin_value.dta` from
   `stata/_sf1_build_and_run.do`) — either run that do-file first or derive the same
   origin×year table from `ody_value_cache` (three lines).
4. **Stata modules** (`stata/`): edit `global root` in `01_setup.do` and `00_master.do`
   (both `D:\MNEs_Trade`), and `global overleaf`. The `$customs`, `$gravity`, `$product`,
   `$country` folders must contain the files named in `10_part0_build.do` §0.5–0.7 (all in
   `../data/raw/` here, flat) and the base.

Keep Ignacio's files unmodified except for these path blocks, so a diff against his copy
stays readable; put new analysis in NEW files (`sf7_*.py`, `wp_*.py`) that import
`_common`.
