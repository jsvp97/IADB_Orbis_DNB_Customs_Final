# Agricultural paper: delivery of round v7 of estimates (1 December 2026)

This round runs everything in `especificaciones_estimaciones_v7_2026-11-30`, including the second tier of v6, on the HS 2007 base. The only parts that could not be estimated are those that need the USDA BICO list (V6-25 BICO groups, column (13) of 15.2 and S1): it could not be downloaded (see the record, section 9). The text of the paper is still version v4.

## What is in each folder

| Folder | Content |
|---|---|
| `1_resultados/` | `WP_paperagro_v7_master_estimates.xlsx`: every estimate, 133 sheets, all on the HS 2007 base. `RESULTS_v7_2026-12-01.md`: the record of the round (request, the HS 2007 base, the decision set, every block of results including nulls and wrong signs, caveats, what was not estimable, suggestions kept apart). |
| `2_figuras/` | `v7_fig1` to `v7_fig8` (main figures; fig8 compares the key event studies without trend and with the two linear trends); `variants/` (the 43 figures of V7-11, `v7_ev_<level>_<outcome>_<type>`); `all_event_studies/` (one figure for every other event-study estimation of the workbook, one folder per sheet); `inherited_v5/` and `inherited_v6/` (the figures of the inherited sheets, re-drawn on the HS 2007 base). |
| `3_codigo/` | The Python scripts and Stata do-files of rounds v4 to v7, in the order in which they run, with a README. |

## Where to start

1. **The record**, section 4: the decision set (K1 to K4, S1 to S5) and how it reads under the rule fixed in advance; section 3: the HS 2007 base; section 7b: the linear trends.
2. **In the workbook**, `Read me` and `Main results`. `Main results` opens with the Decision set and, below it, the Primary set of v6 estimated on the HS 2007 base. Sheet `10.4 HS 2007 base` has the check by origin and year, the classifications in HS 2007 and the comparison with the HS 2017 base (panel D). New sheets: 10.4, 13.1 to 13.12, 14.1 to 14.4, 15.1 to 15.6, 16.1, 16.2, and 17.1 and 17.2 (the event studies re-estimated with a cell x stack linear trend, two versions; record section 7b). `All estimates, one per row` has the columns Role and Block.
3. **The figures:** `8.0 Figure index` lists every figure with its folder; `8.2 Figure data, after entry` has the plotted numbers.
4. **The code**, to check any definition.

## What is not included

No data, intermediate files or program outputs. The customs base matched with Orbis and D&B is confidential; the code runs on the machine that holds it. Paths are in `3_codigo/config/paths.py` and at the top of each do-file.
