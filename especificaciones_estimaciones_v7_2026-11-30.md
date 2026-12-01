# Estimation specifications for round v7 of "Multinational Firms and Agricultural Trade in Latin America"

Date: 2026-11-30. Audience: the coauthor running the estimations. Starting point: the v6 delivery and its workbook, `WP_paperagro_v6_master_estimates.xlsx`. The figures of v5 and v6 quoted here as motivation come from those workbooks (HS 2017 base); where a figure is our count from the numbers of a sheet, the text says so.

**What this document contains.** The requests for round v7: a one-page **Summary**; **Part A**, the new definitions; **Part B**, the HS 2007 base (V7-00) and the corrections to the v6 workbook (V7-01); **Part C**, the new requests of the round by block (V7-02 to V7-13); **Part D**, the second tier of the 2026-11-25 specifications (V6-19 to V6-31), run in full with eight adjustments; **Part E**, the decision set of four tests and five secondaries, fixed before running, and how it will be read; the delivery format; what is not in this round; and the suggested order of work.

**How it relates to the 2026-11-25 document.** Part A of the 2026-11-25 specifications stays valid and is not repeated. All its definitions apply: cells, variables, outcomes, FE, FL, EV and cluster codes, the ASOC and LOC templates, cohort-aligned stacks, what is always reported and roles. This document defines only what is new (Part A below). One change applies to the whole round: products are HS 2007 codes (Part A below). References such as "A.3" or "A.7" point to Part A of the 2026-11-25 specifications. Part D of those specifications is run as written there, with the adjustments listed in Part D below.

## Summary

- **A single round with everything needed to close the story:** the export base in HS 2007, the product classifications merged in HS 2007, the whole workbook estimated on that base and all the pending requests, including the full second tier of v6.
- **What this round is for.** The axis of heterogeneity stays open until the results of this round are in. The six-digit complexity index of v6 is abandoned: complexity is explored at four digits, with three alternative ways of separating high and low. The six-digit index returns only as a secondary, with the corrected index (in HS 2007 codes, measured in years of the sample). The destination pattern is explored.
- **Size.** Fourteen requests (V7-00 to V7-13) and the thirteen requests of the second tier (V6-19 to V6-31), in nine blocks.
- **Nine blocks.** (0) HS 2007 base, in two steps: first the exports in HS 2007 (they already come harmonized; this is checked and, where they are not, they are taken backward); then the product classifications, taken to HS 2007 with one row per code, are merged; the whole workbook on that base. (I) Corrections to the v6 workbook. (II) Symmetric rule in the entry year and control for nomenclature changes, for the two event-study tests. (III) Complexity at four digits with three alternative cuts, and the horse race with that index. (III bis) Capital intensity by stage, with two-way clustering and inside the horse race (from the pattern in sheets `2.1` and `2.5`). (III ter) Full ladder of fixed effects by trait: twelve rungs, all with the cell fixed effect, descriptive. (IV) The destination pattern. (IV bis) Figures and variants of the event studies: every event-study estimation in the workbook has its figure. (V) The full second tier of v6 (V6-19 to V6-31), with eight adjustments.
- **Decision set,** fixed before running: four tests (K1 to K4) that decide the axis, the two event-study pieces in product cells and the destination pattern, and five secondaries (Part E). Inference: the main cluster of each design decides; two cluster variants go next to it (Part A).
- **Delivery.** A single workbook (`WP_paperagro_v7_master_estimates.xlsx`, estimated in full on the HS 2007 base: the v6 sheets re-run and corrected, plus the new ones), figures, record of the round and code, as in v6.

## Part A. New definitions

Each object is defined once, here, and is then cited by its name. Everything else is in Part A of the 2026-11-25 specifications.

### HS 2007 base (applies to the whole round)

Two steps, in this order: first the export base is in HS 2007; then the product classifications, already taken to HS 2007, are merged onto it.

*Step 1: exports in HS 2007.*

- **Starting point.** The export data **already come harmonized in HS 2007** (column `hs07_6d`). `to_hs2017` and the revision inferred by origin and year (`HS_REVISION` of `wp_common.py`) are no longer used. The correction of the Uruguay codes of 2016 to 2018 that lost the leading zero is kept: it is a reading error, not a change of revision.
- **Reason.** `to_hs2017` re-reads the codes of some origins and years as if they were in HS 2012 or in HS 2017, on the basis of a few codes of those revisions, and takes them forward, assigning to a single code those that split. On a base that is already harmonized this changes the product of codes that were right and creates products, exporters and first entries that are not new.
- **Check, by origin and year.** Two indicators: (i) codes exclusive to HS 2007, that is, codes that exist in HS 2007 and not in HS 2012: number and value; (ii) later codes, which are not HS 2007 lines because they were created in HS 2012 or in HS 2017 (the current code already identifies some, for example `080390`): number, rows and share in the agricultural value of the origin in that year, separating those that exist only in HS 2017. A base harmonized in HS 2007 has the former and almost none of the latter.
- **What is done according to the check,** without waiting for an answer from us. The three cases are mutually exclusive:
  - *In HS 2007:* the later codes are less than 1 percent of the agricultural value of the origin in that year, or there are none. The data are left as they come, and those few later codes are taken to HS 2007 one by one with the UNSD conversion table.
  - *In a later revision:* the later codes are 1 percent or more of the value and there are no codes exclusive to HS 2007. All the codes of that origin and year are read in that revision (HS 2017 if there are codes that exist only in HS 2017; otherwise HS 2012) and taken **backward** to HS 2007 with the UNSD conversion table, which assigns each new code to a single HS 2007 code.
  - *Mixed:* the later codes are 1 percent or more of the value and there are also codes exclusive to HS 2007. It is settled code by code: those that are not HS 2007 lines are taken backward and the rest are left.
  - In no case are codes converted forward.
- **Result.** An export base with all the products in HS 2007, and a table that says, for each origin and year, in which of the three cases it fell and how much value was converted.

- **Universe.** Agricultural products are defined with the criterion of the earlier rounds applied to the HS 2007 codes. From here on `p` is a six-digit HS 2007 code, and heading and chapter are those of HS 2007.

*Step 2: product classifications in HS 2007.*

- **One row per HS 2007 code, then the merge.** Each classification that is added to the base is first taken to HS 2007 and left with **one row per HS 2007 code, with no duplicates**; only then is it merged onto the exports of step 1.
  - If the source is in HS 2007, it is used directly.
  - If it is in another revision, for each HS 2007 code we take all the codes of the source linked to it in the UNSD correlation table. If there is only one, the HS 2007 code inherits its value. If there are several, continuous variables take the simple average and categorical variables take the most frequent category (in case of a tie, that of the code with the largest world trade in the revision of the source).
  - For each column we report how many products average or mix categories, and the coverage in products and in value exported.
  - Check: the table of classifications has a single row per HS 2007 code, and the merge with the exports changes neither the number of rows nor the total value exported.
  - Cuts derived from a continuous variable (`high_PCI`, `PCI_tercile`, `cx_mean`, `cx_t13`, `high_PCI4O`, `high_PCI6`, `KLhi_s`, `KL_t3` and the percentile thresholds of panel A of V7-12) are recomputed on the variable already taken to HS 2007, with the exports of the HS 2007 base as weights where applicable. They are not carried over as categories.
- **Products with changes between revisions, `hs_chg`:** 1 if the HS 2007 code has no one-to-one correspondence with HS 2012 or with HS 2017 in the UNSD correlation tables (it was split, merged or redefined). It replaces `hs_n1`. It is used in the robustness "without the products with code changes": even if the base is already harmonized, in those products the harmonization may have left breaks.

### Complexity

- `PCI4A_z`: the four-digit index of the Atlas (column `PCI_p` of `Product classifications`; HS 1992, average 2012 to 2018, the years of the sample), assigned to each HS 2007 product by its heading (the first four digits of the code) and standardized across the agricultural products, unweighted. **Main index of the round.**
- `PCI6_z`: the six-digit index of the OEC, measured in years of the sample and expressed in HS 2007 codes (`PCI6_hs07`), standardized across the products with data. Source: the HS 2012 series of the OEC (average 2012 to 2016) taken to HS 2007 with the rule of the classifications (step 2 above); if the OEC publishes a series in HS 2007 for 2012 to 2018, that one is used. It replaces the `PCI6_z` of v6 (HS 2017, 2018 to 2024), which was measured after the sample. `PCI6_alt` is the v6 index taken to HS 2007, as a control.
- `PCI4O_z`: the four-digit index of the OEC, with the same source, years and rule as `PCI6_z` (`PCI4_hs07`), standardized on its own distribution across the products with data. Robustness only. It is not the `PCI4_z` of v6, which used the mean and the standard deviation of the six-digit index.
- `ubiq_z`: ubiquity computed with BACI in years of the sample and expressed in HS 2007 codes (`ubiq_hs07`), standardized. Source: BACI in HS 2007, average 2012 to 2018; if it is not available, BACI in HS 2012 taken to HS 2007.
- `Technical notes` says which series and which years were used in each index.
- Three cuts of high and low complexity on `PCI_p` (C1 to C3) and one robustness cut on the other source:
  - **C1, weighted median:** `high_PCI` (column of v5; "High" if `PCI_p` is above the median weighted by exports 2012 to 2018). Each group holds half of the value exported.
  - **C2, simple mean:** `cx_mean` = "High" if `PCI_p` is above the simple mean across the products; "Low" otherwise.
  - **C3, extreme percentiles:** `cx_t13` = "High" if `PCI_tercile` = 3, "Low" if = 1, "Middle" if = 2 (terciles weighted by exports, column of v5). The extremes are compared; the middle group is reported and not interpreted.
  - **Robustness with the other source:** `high_PCI4O` = "High" if `PCI4_hs07` is above its median weighted by exports.
- No other complexity cuts are built.

### Symmetric rule in the entry year

- `R⁺(g)`: the rule `R(g)` plus `X_u,g > 0`. It is required of the controls of stack `g`; the treated cells satisfy it by definition (the MNE exports in `g`). Reason: with `R(g)` alone, the treated cell exports in `g` and the comparison cell not necessarily (about one in five stops exporting that year; record of round v6, section 8.1), and a cell that does not export has zero new exporters and zero exports of local (non-MNE) firms by construction.
- Under `R⁺(g)`, `anyXL` in `k = 0` equals 1 in all controls: it is not interpreted. The main average of `anyXL` under `R⁺(g)` is that of `k = 1` and `k = 2`.
- In the placebo (event in `g − 3`, cohorts 2017 and 2018, only years before `g`) the rule is `R⁺(g − 3)` and it is required of both groups: positive exports in `g − 5`, `g − 4` and `g − 3`. The treated cell does not necessarily export in `g − 3`, so there the rule is not satisfied by definition.

### Cluster of the LOC template

When the trait varies by heading or by industry group (`PCI4A_z`, C1 to C3, `KLhi_s`), LOC uses CL-hs4 instead of CL-hs6. It applies to V7-07, to panel F of V7-12 and to the LOC of V6-29.

### Cluster variants

The criterion of each test uses the main cluster of its design. The variants are reported next to it (standard error and p) and do not decide; if a result depends on which one is used, the record of the round says so. Each table reports the number of clusters by dimension.

| Design | Main | Variant 1 | Variant 2 | Reference |
|---|---|---|---|---|
| `odpy` regressions with a product trait (ASOC, horse race, ladder) | CL2: origin–destination pair and HS4 heading | CL2-hs6: origin–destination pair and HS6 product | **CL2-d** (new): destination and HS4 heading | CL-od |
| Event studies in product cells (N1) | CL-op: cell | CL-hs6: product | CL-hs4: heading | |
| Event studies in destination cells (N6) | CL-B: origin–destination pair and origin × product cell | CL2: origin–destination pair and HS4 heading | CL2-d: destination and HS4 heading | |

- In the regressions, variant 1 is less demanding than the main cluster and variant 2 is more demanding. In the event studies both are more demanding than the main one, because they group cells that share a product or a heading.
- CL2-d allows correlation between different origins that sell to the same destination. Errors are not clustered by origin (9), by year (7) or by chapter (24): the groups are too few.
- In V7-12, **CL2-kl** (new) is added: origin–destination pair and farm-type or industry group (48 groups), which is the level at which capital per worker is assigned.
- Where the variants go: V7-05, panel A; V7-06 (all columns); V7-12, panels A, B and D; V7-13, panels A and B; in the event studies, the rows of K2, K3 and K4 and the averages of `NEWL`.

### New exporters at the heading level

- `NEWL_h`: local firms that export in the `op` cell in `t` and did not export any HS6 of the same HS4 heading from the origin in any earlier observed year (since 2012). It neutralizes code changes within the heading.
- In destination cells: `NEWL_inc` = new local exporters of the `odp` cell that already exported product `p` from `o` to another destination in some earlier year; `NEWL_newp` = those that did not. They add up to `NEWL`.

### New fixed effects for destination cells

- EV6c = EV6 plus destination × HS chapter × year (by stack).
- EV6h = EV6 plus destination × HS4 heading × year (by stack).

### Destination regressors

As in Part D of the 2026-11-25 specifications: `hi_d`, `lac_d`, `Dhome`, `Dothm`. New: `Dgrp` = 1, for the `odp` cell of stack `g`, if the group of the entrant MNE already exported to destination `d` from another of the nine origins before `g`.

### Capital intensity by stage

Defined within each stage and used in V7-12:

- `KLhi_s` = 1 if capital per worker is above the ratio of the stage (the `high_mean` of v4: US$112.9 thousand in the farm stage, US$118.2 thousand in the processing stage).
- `KL_z` = log of capital per worker, standardized within the stage.
- `KL_t3` = terciles of products within the stage.

### Ladder of fixed effects (L1 to L12)

Used only in V7-13. The codes L1 to L12 apply only there; FE3 to FE6 keep their meaning in the rest of the workbook. Every rung carries the cell fixed effect (origin × destination × product).

| Rung | Fixed effects in addition to the cell | What it absorbs | Workbook code |
|---|---|---|---|
| **Trunk** | | | |
| L1 | year | Shocks common to all cells | FE3 |
| L2 | destination × year | Cycle and aggregate demand of the destination | |
| L3 | origin × year + destination × year | In addition, the cycle of the origin | |
| L4 | origin × destination × year | Bilateral shocks | FE4 |
| **Product** (L4 plus) | | | |
| L5 | product × year | World shocks by product | |
| **Pair × sector branch** | | | |
| L6 | origin × destination × chapter × year | Shocks of the pair in the chapter | |
| L7 | origin × destination × heading × year | Shocks of the pair in the heading | |
| **Supply and demand branch** (L4 plus) | | | |
| L8 | origin × heading × year + destination × heading × year | Supply and demand by heading | |
| L9 | origin × product × year | Supply of the product in the origin | FE5 |
| L10 | destination × product × year | Demand for the product in the destination | |
| L11 | origin × product × year + destination × product × year | Supply and demand of the product | FE6 |
| **Trend** (L4 plus) | | | |
| L12 | linear trend specific to each cell | Prior growth of the cell | |

- From L1 to L4 each rung contains the previous one. After L4 the branches open; all of them contain L4. Across branches, L9, L10 and L11 contain L5, and L7 contains L8. Within each branch, L7 contains L6 and L11 contains L8, L9 and L10.
- Origin × destination × product × year is not included: it is one fixed effect per observation and leaves nothing to estimate.
- For each rung, the observations kept and the singletons dropped are reported.

### Roles in this round

The roles are those of A.9. In this round `primary` is the exact row of one of the tests K1 to K4 and `secondary` is one of the five declared secondaries S1 to S5 (Part E); `diagnostic` also labels the comparison of bases (V7-00, panel D). In each request, "Role" is that of its main rows; the exceptions are stated.

## Part B. The HS 2007 base and the corrections to the v6 workbook

### B.1 Block 0: HS 2007 base

**V7-00. HS 2007 base and the whole workbook on that base.** Deliverable: sheet `10.4 HS 2007 base`. Role: `descriptive` (counts) and `diagnostic` (comparison of bases). It goes first: everything else depends on it.

- **A. Check and export base in HS 2007** (step 1 of Part A). Origin × year table (9 × 7) with the two indicators of the check, the case in which each origin and year fell, and the value converted. List of the codes converted, with the HS 2007 code to which each one went. Number of agricultural products in HS 2007 (there were 860 in HS 2017).
- **B. Classifications** (step 2 of Part A). `Product classifications` in HS 2007, one row per code, built before it is merged onto the exports. For each column: the source, its revision, how it was taken to HS 2007, how many products inherit a single code of the source and how many average or mix several, and the coverage. Equivalences with the columns of v6:

| v6 workbook (HS 2017) | v7 workbook (HS 2007) |
|---|---|
| `PCI6_hs17` (OEC HS 2017, 2018 to 2024) | `PCI6_hs07` (OEC in years of the sample, in HS 2007 codes): the six-digit index of the round |
| `PCI6_hs12` (control) | `PCI6_alt` (the v6 index taken to HS 2007): control |
| `PCI4_hs17` | `PCI4_hs07` |
| `ubiq_hs17` | `ubiq_hs07` (BACI in years of the sample, in HS 2007 codes) |
| `PCI6_z`, `high_PCI6`, `PCI4_z`, `PCI6_dev`, `ubiq_z` | same names, recomputed with the HS 2007 columns |
| `hs_n1` | `hs_chg` |
| `rauch_bin_con`, `rauch_bin_lib`, `rauch_hom_con`, type of production, stage, capital per worker and the rest | same names, in HS 2007 |

- **C. Universe.** Sheet `10.2` in full on the new base: cells, cohorts with `R(g)` and with `R⁺(g)`, and the counts that decide what is estimated (treated headings for N4, threshold 150; "second MNE" and "last MNE leaves", threshold 300). If N4 exceeds the threshold with the new base, it is estimated as requested in V6-15.
- **D. Comparison of bases.** The six primary tests and the diagnostic of v6 (table "Primary set" of `Main results`), plus the rows "without the 2017 cohort" and "without DOM" of `12.2`, estimated on the HS 2007 base, next to the numbers of the v6 workbook (HS 2017). The tests that use the six-digit index (T1 to T4) go in two rows: with `PCI6_alt`, which is the v6 index and isolates the change of base, and with `PCI6_z`, the corrected index. `diagnostic`.
- **E. The whole workbook on the new base.** All the sheets of the v7 workbook are estimated on the HS 2007 base: the new ones of this round and those inherited from rounds v4 to v6, which are re-run with the same code on the export base in HS 2007 of panel A. The v6 workbook is not touched: it stays as the reference for the HS 2017 base. Where a request says "next to it, the v5 number" or "the v6 number", that number is that of that design estimated on the HS 2007 base. The figures of v5 and v6 that this document quotes as motivation are those of those workbooks (HS 2017).

### B.2 Block I: corrections to the v6 workbook

**V7-01. Corrections to the v6 workbook.** They are applied when the inherited sheets are re-run (V7-00, panel E). Deliverable: the sheets affected and the list of changes in `Technical notes`.

1. **`Product classifications`** (in HS 2007; V7-00, panel B) carries all the columns of v6, with the equivalences of V7-00, and those of this round (`PCI4A_z`, `PCI4O_z`, `PCI6_alt`, `cx_mean`, `cx_t13`, `high_PCI4O`, `hs_chg`, `KLhi_s`, `KL_z`, `KL_t3`, and those of the second tier). In the v6 workbook the 13 new columns of that round were missing.
2. **Pre-trend test of `anyXL`** (`12.1`, `12.3`, placebo): use a single restriction (`b_−3 = 0`), not two.
3. **`NEWL_fw` in `12.2`:** without the 2014 cohort (238 treated cells remain, of the 324).
4. **First stage of `D`** by cohort (`12.1b`) and by group (`12.5`): include `k = 0` (that of `N` already includes it).
5. **Row `R3` of `anyXL` in `12.2`:** estimate it, or add the note of why it cannot be estimated.
6. **`12.5`:** add the baseline means by group.
7. **`10.2`, block 2:** add the counts at the origin × chapter, origin × type of production and origin–destination pair levels.
8. **`10.2`, block 4:** "new exporters in non-one-to-one codes, by cohort" is now counted in the codes with `hs_chg = 1` and over the cells with `R(g)` (today it counts over all first entries).
9. **`12.4`:** complete P1, P4 and P5 in the version by group (today it has P0, P2b and P3, only in destination cells).
10. **`11.1`, panel F:** replace it with two regressions: (i) `ln (XM / N)` on `ln N`, with no interaction; (ii) `ln XM` on `ln N` and `ln N × PCI4A_z`. FE4 and FE6, CL2. Or withdraw the panel with a note.
11. **`10.1`, answer 10:** it is replaced by the table of the check of the revision by origin and year, which goes in `10.4` (V7-00, panel A).
12. **Minor items:**
    - Store the singletons dropped in the regressions from v6 onward (the column `Singletons dropped` is empty in those rows).
    - With EV6 and EV7, "identifying cells" must count the treated cells that have a control in their origin × product × year group, not all the treated cells of the sample.
    - The Sun and Abraham average of v5 must divide by the number of coefficients that exist (with the three-year rule `k = 4` is missing; sheet `4.1`).
13. **Labels of the event-study rows in `All estimates`.** Add a column `Block` with the block of the do-file (`main`, `cohort`, `placebo`, `chk`, `fe`, `het`, `hetplc`) and correct three labels:
    - In `12.3`, the placebo rows carry the same `Panel` ("main; all") as the main estimation; today they can only be told apart by the number of observations (in `NEWL`, 150,431 in the main estimation and 44,763 in the placebo). The same happens in `12.1b` with the placebo of the product cells.
    - In `12.5`, the rows of the destination version (panel C, EV3, CL-B; 11,545 observations in `NEWL`) carry the label "N1, product cells".
    - In `12.2`, the column `Fixed effects` of the EV3 panel says "cell + origin x destination x year"; the do-file absorbs cell, origin × year and type of production × year.

## Part C. Requests of this round

Twelve requests in six blocks (V7-02 to V7-13). Each one states its deliverable, the role of its main rows, the design and, where the v6 results motivate it, why it is asked.

### C.1 Block II: symmetric rule and nomenclature changes

**V7-02. T5 and T6 with the symmetric rule.** Deliverable: sheet `14.1 Symmetric rule`; figure `v7_fig1`. Role: `primary` in two rows (K2 and K3); the row with EV9 is `secondary` (S3); the other variants of `NEWL` and of `anyXL` are `robustness`; the other outcomes, `exploratory`. Why: with `R(g)` alone the treated cell exports in `g` and the comparison cell not necessarily, and a cell that does not export has zero new exporters and zero exports of local firms by construction (Part A).

- **Design:** that of V6-11 (N1, EV2, CL-op) with `R⁺(g)` instead of `R(g)`. The number of comparison cells lost in each stack is reported.
- **Outcomes:** full list of A.3, with `NEWL` and `NL` also by PPML. For `anyXL`, `lnXL`, `lnNL` and `SURVL`, in addition to the average 0 to 2, the average of `k = 1` and `2`.
- **K2 and K3.** K2 is `NEWL`, average 0 to 2. K3 is `anyXL`, average of `k = 1` and `2`, with its 95 percent interval and, next to it, the cluster variants CL-hs6 and CL-hs4 (Part A).
- **Robustness of `NEWL` under `R⁺(g)`,** one row per variant: EV8; EV9 with its support; without the 2017 cohort; without the Dominican Republic and without each of the other origins; without the products with `hs_chg = 1`; cluster CL-hs6 and CL-hs4; PPML; `NEWL_h`; clean `NEWL` (without `big` and without `dest_subset`); fixed composition; placebo in `g − 3`.
- **HonestDiD** for K2 and K3.
- **Column "v6":** next to each row, the v6 number with `R(g)`.

**V7-03. New exporters at the heading level.** Deliverable: sheet `14.2 New exporters by heading`. Role: `robustness`. Design: `NEWL_h` with `R(g)` and with `R⁺(g)`, EV2, CL-op; by cohort. Why: code changes between revisions almost always occur within the heading, so counting at that level neutralizes them without needing the heading level, which had no support in v6 (86 treated headings, sheet `10.2`).

**V7-04. Products with changes between HS revisions.** Deliverable: sheet `14.3 HS revisions`. Role: `descriptive`.

- (a) It refers to the table of the check of `10.4`.
- (b) `hs_chg`: number of products and share in exports; number of treated and comparison cells with `hs_chg = 1`, by stack, in product cells and in destination cells.
- (c) First entries and new exporters by year and origin, in products with and without `hs_chg`.

### C.2 Block III: complexity at four digits

**V7-05. Association by complexity at four digits.** Deliverable: sheet `15.1 Complexity, four digits`. Role: `exploratory` (panels A to E and H) and `descriptive` (panels F and G); K1 is in V7-06.

- **A. Continuous.** Full ASOC, continuous form, with `PCI4A_z`. Cluster CL2, with the variants of Part A.
- **B, C, D. Three cuts.** Full ASOC, by groups, with C1 (`high_PCI`), C2 (`cx_mean`) and C3 (`cx_t13`, equality test between "High" and "Low"). Cluster CL2.
- **E. Another source.** `ln X` and `ln XL` on `ln N` and `ln N × PCI4O_z`, and by groups with `high_PCI4O`; FE4 and FE6.
- **F. What each cut contains.** For C1, C2, C3 and `high_PCI4O`: products, share in exports, composition by `type`, `stage` and `rauch_bin_lib`, and the cross-tabulation between the four cuts.
- **G. Weighted.** Panel A with `ln N`, for `ln X` and `ln XL`, FE4, weighted by the average 2012 to 2018 exports of the `odp` cell. `descriptive`.
- **H. Six digits with the corrected index.** Full ASOC, continuous form, with `PCI6_z` (OEC in years of the sample, in HS 2007 codes); and with `PCI6_alt`, standardized in the same way as `PCI6_z`, only `ln X` and `ln XL` on `ln N`, FE4 and FE6. Cluster CL2. Why: the six-digit index of v6 was in another revision and was measured after the sample; with both things corrected it is looked at again.

**V7-06. Horse race with the four-digit index.** Deliverable: sheet `15.2 Race, four digits`; figure `v7_fig2`. Role: `primary` in two rows (K1); `secondary` in the two rows of S5; the rest `robustness`, as in V6-07. Why: it is the test of whether complexity at the level of product families is an axis of its own (K1, Part E).

- **Columns:** the twelve columns of V6-07 with `PCI4A_z` instead of `PCI6_z`. Same terms (`DIFF`, `FIELD`, `PROC`, `ubiq_z`); `ln X` and `ln XL` on `ln N`, and `ln XL` on `D`; FE4 and FE6; CL2.
- **Common sample:** the cells with data in all the terms of column (11) using `PCI4A_z`. It is the same in the twelve columns, and the number of products is reported. K1 is repeated, as `robustness`, in the sample of products with `PCI6_z`.
- **K1** is the coefficient of `ln N × PCI4A_z` in column (10) with FE4, for `ln X` and for `ln XL`.
- **Four more columns:** (10b) column (10) with `DIFF` defined with `rauch_bin_lib`; (10c) column (10) with the "High" dummy of C1 instead of the continuous index; (10d) column (10) with `PCI4O_z`; (10e) column (10) with `PCI6_z` (six digits, OEC in years of the sample, in HS 2007 codes) instead of `PCI4A_z`. The coefficient of `ln N × PCI6_z` in (10e) with FE4, for `ln X` and for `ln XL`, is S5. Column (10e) is estimated in the common sample restricted to the products with `PCI6_z`, the same sample in which K1 is repeated.
- **Cluster variants:** in all the columns, next to the standard error with CL2, those of CL2-hs6 and CL2-d, and the p of CL-od (Part A).
- **Leave-one-out** for `ln N × PCI4A_z` (ten products and nine origins), FE4.

**V7-07. Location by complexity at four digits.** Deliverable: sheet `15.3 Location, four digits`. Role: `exploratory`. Design: full LOC with `PCI4A_z` and with C1, C2 and C3; variants weighted by `X_opy` and conditional on `N ≥ 1`. Why: in v5 presence rose with the four-digit index; the reading in value is missing.

**V7-08. Event studies by complexity, type and differentiation.** Deliverable: sheet `15.4 Events by product group`; figure `v7_fig3`. Role: `exploratory`.

- **Design:** heterogeneity by interaction (design of V6-14) with the cuts C1, C3, `type`, `rauch_bin_lib` and stage × `KLhi_s` (V7-12).
- **Two levels:** N1 with `R⁺(g)` (outcomes `NEWL`, `anyXL` in `k = 1, 2`, `lnX`); and N6, expansion event with EV6 and `R⁺(g)` (outcomes `NEWL`, `lnNL`, `lnX`).
- **Reported:** equality test, pre-trend test and placebo by group, and baseline means.

### C.3 Block III bis: capital intensity by stage

**V7-12. Capital intensity by stage, with two-way clustering and inside the horse race.** Deliverable: sheet `15.5 Capital by stage`. Role: `exploratory`; it does not enter the decision set of this round.

Why. In sheets `2.1` and `2.5` (round v5, errors clustered by origin–destination pair), counting each distinct partition once per set of fixed effects (our count; "high" and "low" are the groups of high and low capital intensity, and the number in parentheses is the count with p < 0.05):

| Stage | Exports of | With `ln N` | With `D` |
|---|---|---|---|
| Farm | all firms | high > low in 34 of 41 (32 with p < 0.05) | high > low in 38 of 44 (12) |
| Farm | local firms | high > low in 31 of 39 (19) | high > low in 35 of 43 (21) |
| Processing | all firms | no pattern: 22 against 21 | high > low in 42 of 44 (18) |
| Processing | local firms | **low > high in 39 of 42 (11)** | high > low in 36 of 44 (19) |

Three things remain unknown: (i) whether the pattern survives two-way clustering; (ii) whether it is a gradient or a group of products (in the farm stage the high-intensity group is almost entirely grains and oilseeds, 48.6 percent of the exports of the stage; in the processing stage the low-intensity group is meat and seafood; terciles and quartiles are not monotonic); (iii) whether it adds anything to type of production.

Definitions: `KLhi_s`, `KL_z` and `KL_t3`, within each stage (Part A).

- **A. The cuts of `2.1` with CL2.** Full ASOC by stage (`ln X` and `ln XL` on `ln N` and on `D`; FE3 to FE6), in all the distinct partitions of `2.1`.
  - Farm stage, nine (in thousands of US$): 30, 55, median of products (59.3), 90, 75th percentile of products (96.7), ratio of the stage (112.9; same partition as 120), median of exports (133.5), 150 and 75th percentile of exports (261.2).
  - Processing stage, ten: 70, 100, ratio of the stage (118.2), median of products (120.1), 130, 75th percentile of products (137.8), 150, median of exports (159.0; same partition as 180), 240 and 75th percentile of exports (249.7).
  - In addition, the alternative measures of `2.5`, split at the median of exports: in the farm stage, assets per worker, machinery per acre and machinery per dollar of sales; in the processing stage, capital stock of the industry per worker and capital per dollar of value added.
  - Equality test in each one. Cluster variants: CL2-hs6, CL2-d and CL2-kl (Part A). Next to it, the v5 number with CL-od.
- **B. Gradient.** `ln N × KL_z` and `D × KL_z` by stage, FE4 and FE6, CL2 with its variants; and by `KL_t3`, with an equality test between the three groups.
- **C. What is behind each group.** Sheet `2.2` (one coefficient per farm type or industry) with CL2, for the groups with at least 1 percent of the exports of their stage; with products, share in exports and composition by `type`.
- **D. Horse race by stage.** Column (10) of V7-06 estimated separately in each stage (without `PROC`, which is constant within the stage), adding `ln N × KLhi_s` (`D × KLhi_s` in the version with `D`); and the same without `FIELD`. `ln X` and `ln XL` on `ln N`; `ln XL` on `D`; FE4 and FE6; CL2 with its variants. Reading: if the capital coefficient goes to zero when type of production enters, capital intensity is not an axis of its own.
- **E. The two measures of presence, always side by side.** In the processing stage the sign changes between `ln N` and `D`; the table reports both and the number of cells with `N ≥ 1` in each group.
- **F. Location by stage.** Full LOC with `KLhi_s` by stage; variants weighted by `X_opy` and conditional on `N ≥ 1`.
- **G. Event study.** The cut stage × `KLhi_s` (four groups) is added to V7-08, at the two levels.

### C.4 Block III ter: ladder of fixed effects by trait

**V7-13. Full ladder of fixed effects by trait.** Deliverable: sheet `15.6 Fixed effects ladder`. Role: `descriptive`; it does not enter the decision set.

Why. In v6 the interactions by trait were estimated with FE3 to FE6, and the horse race with FE4 and FE6. Almost all of them hold up to FE5 and weaken with FE6, which keeps about one third of the observations. Example (v6 workbook, `11.1`, `ln XL` on `ln N × PCI6_z`, CL2; standard errors in parentheses): −0.076 (0.033), −0.082 (0.034), −0.054 (0.030) and −0.036 (0.050) with FE3, FE4, FE5 and FE6; observations 53,642, 51,923, 47,854 and 17,911. What is missing is to see, with the same rule for all the traits, which shocks each one survives. For that we use a ladder of twelve sets of fixed effects, all with the cell fixed effect, that add control step by step.

Fixed effects: the ladder L1 to L12 (Part A), used only in this request.

- **Traits.** `FIELD`, `PROC`, `DIFF` (with `rauch_bin_con`, as in the horse race), `DIFF` with `rauch_bin_lib`, `PCI4A_z`, `PCI6_z`, `ubiq_z` and `KLhi_s` (the last one by stage, as in V7-12).
- **A. Each trait alone.** `ln X` and `ln XL` on `ln N` and `ln N ×` trait, and on `D` and `D ×` trait; L1 to L12; CL2, with the variants CL2-hs6 and CL2-d and the p of CL-od next to it. Sample: the common sample of V7-06 for all the traits, except `PCI6_z`, which uses the products with `PCI6_z`.
- **B. Horse race.** Column (10) of V7-06 and the horse race by stage of panel D of V7-12, with L1 to L12 (in those requests they go only with FE4 and FE6, which are L4 and L11); CL2 with its variants.
- **C. Summary.** One row per trait, dependent variable and measure of presence. A rung "is reached" if the coefficient keeps the sign of L4 with p < 0.10 (CL2) and the rung keeps at least one quarter of the observations of L4; with fewer, it is reported but does not count. Columns: last rung reached in the trunk (L1 to L4); whether L5 is reached; last rung reached in the pair × sector branch (L6 and L7); in the supply and demand branch, whether each of L8, L9, L10 and L11 is reached, because L8, L9 and L10 have no order among themselves; and whether L12 is reached. One set of columns for the trait alone and another for the horse race. Next to it, the observations of each rung.
- **Reading fixed in advance.** The first three are applied in this order.
  - It does not reach L4: it does not survive the bilateral shocks. It stays as a descriptive fact, even if it reaches some later rung, which is reported.
  - It reaches L4 and L11: candidate for the effects section. If in addition it does not reach L12, we say that it cannot be told apart from the prior growth of the cell.
  - It reaches L4 but not L11: an association that holds within the cell and survives the bilateral shocks, but not the supply and demand shocks of the product. It is reported with that caveat, stating at which rung of the branch it is lost: L8 is the version by heading; L9 and L10 are supply alone and demand alone.
  - L5 and the pair × sector branch are read as robustness of L4.
- **Cluster.** The criterion of "is reached" uses CL2. CL-od goes only as a reference. The trait varies by product or by heading, and clustering only by origin–destination pair understates the standard error.

### C.5 Block IV: the destination pattern

**V7-09. Expansion of the destinations of the MNE and entry of local firms.** Deliverable: sheet `16.1 Destination pattern`; figures `v7_fig4` and `v7_fig5`. Role: `primary` in one row (K4); `secondary` in the rows of S2 and S4; the rest `exploratory`. Starting point: in v6, with EV6, the arrival at a destination of an MNE that already exported the product is followed by +0.190 new local exporters in that destination (SE 0.044; pre-trend p 0.64; `12.3`, panel D).

- **A. Symmetric rule.** Panel D of V6-13 (expansion event, EV6, CL-B) with `R⁺(g)` applied to the exports of the `odp` cell. Short list of outcomes, plus `NEWL_inc` and `NEWL_newp`. Next to them, the v6 numbers.
- **B. Demand shock in the destination.** Panel A of this request with EV6c and with EV6h, reporting the support (treated cells with a control in the same destination × chapter × year, and in the same destination × heading × year). K4 is `NEWL` with EV6c.
- **C. Which destinations.** Panel A (EV6) and the row of K4 (EV6c), splitting the events by destination: (i) country of the parent of the entrant (`Dhome`); (ii) destination that the group already served from another origin before `g` (`Dgrp`) and that is not that of the parent; (iii) the rest. The three groups are mutually exclusive, in that order of priority. A single estimation per set of fixed effects, with `Treat × k ×` group and an equality test; S4 is the equality test between (ii) and (iii) with EV6c. Also by `hi_d` and by `lac_d`.
- **D. Which products.** Panel A by the product cuts of V7-08 (C1, C3, `type`, `rauch_bin_lib` and stage × `KLhi_s`); it goes in `15.4`.
- **E. Other forms.** PPML for `NEWL` and `NL`; placebo in `g − 3` (with EV6 and with EV6c; that of EV6c is the one in the criterion of K4); fixed composition; by cohort; without the products with `hs_chg = 1`; without each of the nine origins (`NEWL`, EV6); cluster CL2 and CL2-d for `NEWL` with EV6 and with EV6c. The placebo uses the rule `R⁺(g − 3)` of Part A.
- **F. Who they are.** A table like that of `12.7` for the new local exporters of the treated destination cells: provenance (`NEWL_inc`, `NEWL_newp`), persistence in `t + 1`, relative size; treated against controls.

**V7-10. Presence in other destinations, by group.** Deliverable: sheet `16.2 Other destinations`. Role: `exploratory`. Design: `ln XL`, `ln NL` and `NEWL` on `D` and `Dotros`, FE4, CL2; total and with the two regressors interacted with `type`, `rauch_bin_lib` and C1. Why: in v6 `Dotros` is associated with +0.104 in the exports of local firms (`12.4`).

### C.6 Block IV bis: figures and variants of the event studies

**V7-11. Figures by estimator, by rule, by fixed effects and by cohort.** Deliverable: sheet `14.4 Event study variants` (block 1: the numbers of type (a); block 2: the variants of types (b) to (d) that are not in another sheet, which are estimated as part of this request) and figures `v7_ev_*`. Role: `robustness`; it does not enter the decision set. Why: v6 kept a single estimator and six figures. The variants are needed to judge the stability of the results, and so is the usual figure with the five estimators.

- **Outcomes.** In product cells (N1): `NEWL`, `anyXL`, `lnXL`, `lnX` and `NL`. In destination cells, expansion event (N6): `NEWL`, `lnNL` and `lnX`.
- **Four types of figure,** one per outcome and level:
  - **(a) By estimator, with no rule of prior history (`R0`),** only in N1. It is the only sample where the standard estimators are comparable, because there is no condition to align by cohort. Series: OLS with cell and origin × year fixed effects; Callaway and Sant'Anna with never-treated cells; Sun and Abraham; Borusyak, Jaravel and Spiess; de Chaisemartin and D'Haultfœuille; and the stacked estimator on the same sample. The note says how origin × year enters in each one (`csdid` does not admit it).
  - **(b) By comparison rule,** aligned stacked estimator: `R(g)`, `R⁺(g)`, `R3(g)`, `R0` and fixed composition.
  - **(c) By fixed effects,** aligned stacked estimator with `R⁺(g)`. N1: EV2, EV3, EV4, EV8 and EV9. N6: EV3, EV6, EV6c and EV6h.
  - **(d) By cohort,** aligned stacked estimator with `R⁺(g)`.
- **Window.** The coefficients from −4 to +4 are shown. Those of −4, +3 and +4 go in a lighter tone, with the note "identified by few cohorts" (one in +4, two in +3 and up to three in −4). The main number is still the average 0 to 2 (for `anyXL` under `R⁺(g)`, that of `k = 1` and `2`).
- **Coefficients that are zero by construction.** They are drawn at zero with a hollow marker and the note says so; they are not left blank. Typical case: `anyXL` two years before entry. With the rule of two prior years both kinds of cells export in `g − 1` and in `g − 2`, and before entry all exports are those of local firms, so the difference is zero and has no variance (that is why that point does not appear in the v6 figures).
- **Format.** That of v5: series offset within each period, 95 percent intervals, base year −1, reference lines, legend and note with sample, fixed effects and cluster. Titles, axis labels, legends and notes in English. Data in `8.2`, index in `8.0`.
- **Count.** That is 29 figures of types (a) to (d): 20 in N1 (five outcomes by four types) and 9 in N6 (three outcomes by types b, c and d).
- **General rule: every event-study estimation in the workbook has its figure.** In v6 there were six figures, and the workbook held, undrawn, the eleven outcomes of `12.1`, the 24 variants of `12.2`, the cohorts of `12.1b` and `12.3`, the four panels of `12.3`, the placebo and the groups of `12.5`. The figures are generated with a script from `All estimates` (that is why the column `Block` of V7-01, point 13, is needed). In addition to (a) to (d), 14 more figures:
  - **(e) All outcomes,** one panel per outcome: one figure per level (N1 and N6).
  - **(f) Placebo against the real event,** one panel per outcome of the short list: one figure per level.
  - **(g) By group,** one series per group and one panel per cut (C1, C3, `type`, `rauch_bin_lib`, stage × `KLhi_s`): one figure per outcome and level of V7-08 (six).
  - **(h) Without each origin,** `NEWL`: one figure per level.
  - **(i) Summary of variants,** average 0 to 2 of `NEWL` in all the variants, with its interval: one figure per level.
- **Format reference:** the attached reference figures (`v6x_fig01` to `v6x_fig19`), which we drew from the v6 workbook, and the script that draws them (`plot_v6_variants.py`).

## Part D. Second tier of v6, in full (block V)

The thirteen requests V6-19 to V6-31 are run **as written in Part D of the 2026-11-25 specifications**, in sheets `13.1` to `13.12` and in `12.2`, with these adjustments:

1. **Where Part D says `PCI6_z` or `high_PCI6`,** use `PCI4A_z` and C1 (`high_PCI`), which are the main index and the main cut of the round. It affects V6-21, V6-22, V6-23, V6-24, V6-27, V6-28 and V6-29. Outside the inherited sheets, which use it recomputed (V7-00, panels B and E), the corrected `PCI6_z` enters only in V7-00 (panel D), V7-05 (panel H), V7-06 (column 10e) and V7-13.
2. **V6-19 (HS4 ring), V6-20 (decomposition of `NEWL`) and V6-31 (alternative inference):** run with `R(g)` and with `R⁺(g)`. In V6-19 and V6-20 the two rules go in the same sheet; in V6-31 the two rows with `R(g)` go in `12.2` and the two with `R⁺(g)` in `14.1`.
3. **V6-21 (second MNE) and V6-30 (last MNE leaves):** both are run if the counts on the new base (V7-00, panel C) exceed the threshold of 300 events in product cells; in the v6 workbook they were 439 and 448. Add the interaction with `FIELD`; in V6-21 it goes in addition to the complexity interaction (V6-30 has no complexity interaction in Part D).
4. **V6-22 (leads and lags):** add the interaction with `FIELD`.
5. **V6-25 (position in the chain):** column (13) of the horse race goes in `15.2` (not in `11.3`), on column (10) of V7-06, for `ln X` and `ln XL`, FE4 and FE6, CL2; its term `ln N ×` 1[`bico` = Bulk] with FE4 is S1 (`secondary`).
6. **V6-28 (activity of the MNE):** first the coverage including the primary NAICS code of D&B, by number of MNEs and by value exported. With NAICS, the classes are: `trader` = sector 42; `producer` = sector 11 and subsectors 311 and 312; `other` the rest. The table is delivered whatever the coverage, with the coverage by group next to it; with less than 80 percent of the value it is not interpreted.
7. **V6-27 (parent market) and V6-28:** the differentiation cut is `rauch_bin_lib`, as in the new requests of this round.
8. **Product classifications of Part D** (BICO and `processing_degree_v2` in V6-25, and any other): they are taken to HS 2007 with the rule of step 2 of Part A. Where Part D says HS 2017, read HS 2007.

## Part E. Decision set and how the results will be read

The decision set is fixed now, in writing, before the estimations are run. All the tests are assessed on the HS 2007 base and with the main cluster of their design. The cluster variants are reported next to them and do not decide.

### E.1 Tests

| Test | What it decides | Exact row | Criterion |
|---|---|---|---|
| K1 | Whether complexity at the level of product families is an axis of its own | `ln N × PCI4A_z` in column (10) of `15.2`, FE4, CL2, for `ln X` and for `ln XL` | Negative with p < 0.10 in at least one of the two, with the same sign in FE6 |
| K2 | Whether entry is followed by new local exporters | `NEWL`, N1, `R⁺(g)`, average 0 to 2, EV2, CL-op (`14.1`) | Positive, p < 0.05; pre-trend p ≥ 0.10; placebo in `g − 3` not significant at 10 percent; same sign without the 2017 cohort and with `NEWL_h` |
| K3 | Whether displacement can be ruled out | `anyXL`, N1, `R⁺(g)`, average of `k = 1` and `2`, EV2, CL-op (`14.1`) | Lower bound of the 95 percent interval above −0.05; placebo of `anyXL` in `g − 3` not significant at 10 percent |
| K4 | Whether the destination pattern survives a demand shock in the destination | `NEWL`, N6, expansion event, `R⁺(g)`, average 0 to 2, EV6c, CL-B (`16.1`) | Positive, p < 0.05; pre-trend p ≥ 0.10; placebo in `g − 3` not significant at 10 percent; at least 150 treated cells with support |

### E.2 Declared secondaries

They are read with their p and do not decide.

- S1: `ln N ×` 1[`bico` = Bulk] in column (13) of `15.2`, FE4, CL2, for `ln X` and for `ln XL`.
- S2: K4 with EV6h, reported with its support.
- S3: K2 with EV9.
- S4: equality of K4 between the destinations that the group already served and the rest (groups (ii) and (iii) of panel C of `16.1`, with EV6c).
- S5: `ln N × PCI6_z` in column (10e) of `15.2`, FE4, CL2, for `ln X` and for `ln XL` (complexity at six digits with the corrected index).

### E.3 How the decision set will be read (fixed in advance)

- **K1 is met:** complexity at four digits stays as an axis next to type of production. **K1 is not met:** the axis is type of production (grains and oilseeds) and position in the chain, with differentiation for local firms, as v6 indicated.
- **K2 is not met:** the estimate for new exporters in product cells was in large part the asymmetry of the entry year or the forward conversion of codes; the effects section rests on K4.
- **K3 is not met** (because of the interval or because of the placebo): "they do not displace" stays as "inconclusive". In the v6 workbook (`12.1b` for product cells, `12.3` for destination cells) the placebo of `anyXL` gives +0.075 (SE 0.040) in product cells and +0.140 (0.014) in destination cells, the same size as the real event in destination cells (+0.131). That of `NEWL` is clean at both levels (−0.148, SE 0.156, and −0.026, SE 0.040). That is why K2, K3 and K4 carry the placebo condition.
- **K4 is met:** the destination pattern becomes the central result of the effects section. **K4 is not met:** it stays as an association. **Fewer than 150 treated cells with support with EV6c:** K4 cannot be assessed and the row with EV6 is read as `exploratory`.

### E.4 Everything else

Everything else is `exploratory`, `robustness` or `descriptive`, with the column `Role`.

## Delivery format

1. **Workbook.** `WP_paperagro_v7_master_estimates.xlsx`, estimated in full on the HS 2007 base (V7-00, panel E): the sheets of the v6 workbook re-run, with the corrections of V7-01, and the new sheets `10.4`, `13.1` to `13.12`, `14.1` to `14.4`, `15.1` to `15.6`, `16.1` and `16.2`. The v6 workbook is not modified.

| Sheet | Request | Content |
|---|---|---|
| `10.4 HS 2007 base` | V7-00; V7-01, point 11 | Check of the revision by origin and year and export base in HS 2007, classifications in HS 2007, universe, comparison of bases |
| `13.1` to `13.12` | V6-19 to V6-30 | Second tier, with the sheet names given in Part D of the 2026-11-25 specifications |
| `14.1 Symmetric rule` | V7-02; V6-31 | N1 with `R⁺(g)` (K2, K3, S3); the two rows of V6-31 with `R⁺(g)` |
| `14.2 New exporters by heading` | V7-03 | `NEWL_h` with `R(g)` and with `R⁺(g)` |
| `14.3 HS revisions` | V7-04 | `hs_chg`: products, affected cells, first entries and new exporters |
| `14.4 Event study variants` | V7-11 | Numbers of the figures of type (a); variants of types (b) to (d) that are not in another sheet |
| `15.1 Complexity, four digits` | V7-05 | Association by complexity, panels A to H |
| `15.2 Race, four digits` | V7-06; V6-25 | Horse race with `PCI4A_z` (K1), columns (10b) to (10e) (S5), leave-one-out; column (13) (S1) |
| `15.3 Location, four digits` | V7-07 | Location with `PCI4A_z` and with C1 to C3 |
| `15.4 Events by product group` | V7-08; V7-09, panel D; V7-12, panel G | Heterogeneity by interaction in N1 and in N6 |
| `15.5 Capital by stage` | V7-12 | Panels A to F |
| `15.6 Fixed effects ladder` | V7-13 | Ladder L1 to L12 by trait, panels A to C |
| `16.1 Destination pattern` | V7-09 | Panels A to C, E and F (K4, S2, S4) |
| `16.2 Other destinations` | V7-10 | `D` and `Dotros`, total and by group |

2. **`Main results`.** A table "Decision set" at the top, with K1 to K4 and S1 to S5, below the table "Primary set" of v6.
3. **`All estimates`.** The same columns as in v6 plus `Block` (V7-01, point 13); `Request` with the codes V7-xx and V6-19 to V6-31.
4. **Variant figures.** The 43 variant figures of V7-11 (`v7_ev_<level>_<outcome>_<type>`, with `<outcome>` = `all` in the figures with several outcomes; 29 of types (a) to (d) and 14 of types (e) to (i)), in a subfolder `figures_v7\variants\`. New sheet `14.4 Event study variants`.
5. **Figures.** In `figures_v7\`, PDF and PNG, with their data in `8.2`:

| Figure | Content |
|---|---|
| `v7_fig1` | N1 with `R(g)` and with `R⁺(g)`: `NEWL` and `anyXL` |
| `v7_fig2` | Leave-one-out of `ln N × PCI4A_z` |
| `v7_fig3` | Heterogeneity in N1 and in N6 |
| `v7_fig4` | Destination pattern: `NEWL` with EV6, EV6c and EV6h |
| `v7_fig5` | Destination pattern by type of destination |
| `v7_fig6` onward | Those of the second tier that apply (second MNE, last MNE leaves, ring) |

6. **Record, README and code.** Record of the round in `.md`, README and a code folder with the v7 scripts, as in v6. A single zip.
7. **Language.** Everything delivered is in English: the workbook, the figures (titles, axis labels, legends and notes), the record of the round and the README.

## Not in this round

- Local firm × product (N9) and diversification at the firm level.
- Unit values (the raw data have kilograms: a later round).
- New destinations with a hazard design (N7).
- The heading level N4, unless it exceeds the threshold with the new base (V7-00, panel C).
- Any cut, estimator or sample that is not in this document.

## Suggested order of work

The order follows what must exist before what.

1. **V7-00, first: everything else depends on it.** Panels A to C (check and export base in HS 2007, classifications in HS 2007 and universe) come before any estimation. The counts of panel C decide whether N4 is estimated (150 treated headings) and the two alternative events of the second tier (300 events).
2. **The inherited sheets, re-run on the HS 2007 base with the corrections of V7-01** (V7-00, panel E). Panel D of V7-00 takes the primary set of v6 from them. The column `Block` and the corrected labels of `All estimates` are needed by the script that draws the figures of V7-11.
3. **The other constructions of Part A.** `hs_chg` is needed for rows of V7-02 and of V7-09. Sheet `14.3` (V7-04) requires no estimation.
4. **In parallel, the regressions and the event studies.** Regressions: `15.1` to `15.3`, `15.5`, `15.6` and `16.2`. Column (10) of V7-06 comes before panel D of V7-12 and before column (13) of V6-25. V7-13 uses the common sample of V7-06, and its panel B follows column (10) of V7-06 and panel D of V7-12. Event studies: `14.1`, `14.2` and `16.1`; then `15.4` (V7-08), which takes the cut stage × `KLhi_s` of V7-12 and holds panel D of V7-09.
5. **The second tier (Part D).** It uses `PCI4A_z`, C1 and `R⁺(g)`, so it follows steps 1 to 3. In V6-28 the coverage table comes first.
6. **Last, sheet `14.4` and the figures of V7-11,** which are drawn from `All estimates` once all the event-study rows exist.

Everything requested is reported, including nulls and opposite signs (rule 3 of A.1).
