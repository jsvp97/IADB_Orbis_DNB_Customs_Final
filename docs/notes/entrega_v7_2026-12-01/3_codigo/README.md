# Code of rounds v4 to v7 of the agricultural paper

Code only: the Python scripts and the Stata do-files. No data, no intermediate files and no outputs. The customs base matched with Orbis and D&B is confidential and stays with the team.

File names are those of the repository (`stylized_facts/python`, `stylized_facts/stata`, `src`). They are not renumbered because the scripts import each other; the order of execution is the table below.

## How to run

- **Python** 3.10, from the folder `python/`. Packages: pandas 2.1.4, numpy 1.26.4, pyfixest 0.50.1, pyarrow 23.0.1, scipy 1.13.1, statsmodels 0.14.6, matplotlib 3.10.9, openpyxl 3.1.2, pyreadstat 1.3.5, pycountry 26.2.16.
- **Stata** 18 MP: `StataMP-64.exe /e do <do-file> <arguments>`. SSC commands: reghdfe, ppmlhdfe, csdid, eventstudyinteract, did_imputation, did_multiplegt_dyn, jwdid, xtevent, honestdid, distinct.
  - Each run uses its own copy of the do-file in its own folder: Stata reads the do-file line by line while it runs, so editing it mid-run stops the run.
  - From bash (Git Bash) set `MSYS_NO_PATHCONV=1`, otherwise `/e` is turned into a path.
- **Paths:** Python in `config/paths.py` (read by `wp_common.py` one folder above `python/`); do-files set `global ROOT` at the top.
- **Base of round v7:** every script runs with the environment variable `WP_HS07=1` (HS 2007 codes, own folders `data/intermediate/wp_hs07` and `output/wp_2012_2018_hs07`), plus `WP_YEARS=2012-2018 WP_SCOPES=agro`. Without `WP_HS07` the scripts of v4 to v6 reproduce the HS 2017 rounds unchanged; the corrections of round v7 (V7-01) are active only with `WP_HS07=1`.

## Order of execution (round v7, HS 2007 base)

| # | File | What it does |
|---|---|---|
| 1 | python/_common.py, python/wp_common.py | Shared helpers, paths and loaders; `WP_HS07=1` switches to HS 2007 codes (`to_hs2007`) and own folders. Imported only. |
| 2 | python/wp_agro_v7_hs07.py | V7-00 A: check of the HS revision by origin and year (codes exclusive to HS 2007, later codes); the map that takes later codes backward to HS 2007 with the UNSD conversion tables. Run without `WP_YEARS`. |
| 3 | (one line) `python -c "import wp_common as W; W.build_cube(force=True)"` with `WP_HS07=1` and no `WP_YEARS` | The parent cube on the HS 2007 base. |
| 4 | python/wp_agro_croptype.py, wp_agro_capital.py, wp_agro_paper.py, wp_agro_note_v3.py | Type of production by heading, US capital per worker, helpers. Imported only. |
| 5 | python/wp_agro_v7_classes.py | V7-00 B: the classification table in HS 2007, one row per code (average or mode of the linked HS 2017 codes). Replaces `wp_agro_classification.py` in this round. |
| 6 | python/wp_agro_v4_data.py | Cells odpy and opy, firm rows, product classes, event panels (v4). |
| 7 | python/wp_agro_v5_data.py, wp_agro_v5_data2.py | Capital cut-offs, Atlas PCI by the HS 2007 heading (PCI4A), full Rauch, other capital measures. |
| 8 | python/wp_agro_v6_data.py | PCI6_hs07, PCI4_hs07 (OEC HS 2007, 2012-2018), ubiq_hs07 (BACI HS 2007), PCI6_alt, hs_chg and the v7 columns (PCI4A_z, PCI4O_z, cx_mean, cx_t13, high_PCI4O, KLhi_s, KL_z, KL_t3, stage_KL). |
| 9 | python/wp_agro_v5_events.py, wp_agro_v6_events.py | Event panels of v5 and the cohort-aligned stacks of v6. |
| 10 | python/wp_agro_v4_est.py, wp_agro_v5_est.py (+ v5_est2), wp_agro_v5_match.py, wp_agro_v6_est.py | Inherited regressions re-run on the HS 2007 base. |
| 11 | stata/wp_agro_v4_event.do (A, B), wp_agro_v4_ppml.do, wp_agro_v5_event.do (parts A, B, E and their blocks), wp_agro_v6_event.do (A, B; main, cohort, placebo, chk, fe, het, hetplc, bridge) | Inherited event studies re-run on the HS 2007 base. |
| 12 | python/wp_agro_v7_events.py | R+(g), NEWL_h, NEWL_inc and NEWL_newp, destination groups, HS4 ring, parts of NEWL, second MNE and last MNE stacks, R0 panel, universe additions. |
| 13 | stata/wp_agro_v7_event.do | Event studies of v7. Arguments: level (A or B) and block (A: rpmain, rpcohort, rpchk, rpplc, newlh, het7, hetplc7, ring, decomp, second, last; B: dmain, dfe, dgrp, dE, rpplc, rpcohort, het7, hetplc7, var) and an optional third argument for the cell x stack linear trend: `lt` (trend over the full window, absorbed as cs#c.year, k = -4 left out as a second reference period) or `pt` (trend fitted on the untreated years only and subtracted from the outcome, OLS only); output `ev7_<level>_<block>_<trend>.dta` (26 jobs, 2026-12-01). The standard estimators on R0 (type a of V7-11) run with `wp_agro_v5_event.do A std g_r0` pointed at `data/intermediate/wp_hs07/v7/r0`. |
| 14 | src/17_wp_extract_activity_codes.do | D&B primary NAICS and Orbis NAICS of the matched exporters (V6-28). Reads the full base once. |
| 15 | python/wp_agro_v7_est.py | Regressions of v7, by step: c4, race4, loc4, cap, ladder, dest, tier2, basecmp, infer. |
| 16 | python/wp_agro_v7_workbook.py | The v7 workbook (it runs the v5 and v6 builders on the HS 2007 base, adds the v7 sheets) and every figure. Uses wp_agro_v5_labels.py, wp_agro_v5_workbook.py, wp_agro_v6_answers.py, wp_agro_v6_workbook.py. |
| 17 | python/wp_agro_delivery.py | This delivery folder and its zip. |

Earlier rounds (HS 2017 base), for reference: v4 = steps 6, 10 and 11 with `WP_HS17=1` and `wp_agro_classification.py`, plus `wp_agro_v4_workbook.py`, `wp_agro_v4_exhibits.py`, `wp_agro_v4_paper.py`; v5 = `wp_agro_v5_*`; v6 = `wp_agro_v6_*` (as in the v6 delivery).

## Data read

- **Matched customs base:** `data/intermediate/wp/fdpy_base`, built by `src/15_wp_extract_fdpy.do`. Confidential.
- **Small files in `data/raw/`:** product characteristics, HS concordances, gravity, income groups.
- **Public downloads in `data/raw/external/` and `data/raw/unsd/`:** UNSD HS correlation and conversion tables (HS 2017 x HS 2007, HS 2017 x HS 2012, HS 2012 x HS 2007); 2017 Census of Agriculture (USDA NASS) and NBER-CES; Rauch classification; Atlas and OEC PCI (HS 2017, HS 2012 and HS 2007); BACI through the OEC (HS 2017 and HS 2007).

The specification of each round is at the root of the repository (`especificaciones_estimaciones_v4_2026-11-17.md` to `..._v7_2026-11-30.md`). The codes V7-xx, V6-xx, K1 to K4 and S1 to S5 are those of those documents.
