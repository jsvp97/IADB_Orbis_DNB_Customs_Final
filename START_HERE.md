# START HERE — Multinational Firms and Trade in Latin America (empirics)

**Folder:** `C:\Sebas BID\Orbis_DNB_Customs_Final\` — git repo, remote `github.com/jsvp97/IADB_Orbis_DNB_Customs_Final` (private).
**Owner:** Sebastián Velásquez Palacios (IDB). Coauthors: Christian Volpe Martincus (IDB), Ignacio Marra de Artiñano (ULB & ECARES), Gabriel Scattolo (IDB).
**Set up for continued work on:** 2026-09-03.

This is the ONE folder to work from for the empirical side of the project. The old
working folder `C:\Sebas BID\Orbis_DNB_Customs\` now only matters for the big data files
(20–48 GB each) that cannot live in a repo; everything else useful was brought here.

---

## What this project is

Ten Latin American customs datasets (firm × HS6 product × destination × year, 2006–2022)
matched to Orbis and Dun & Bradstreet so that every exporter is classified as a foreign
multinational affiliate, a domestic multinational, or an independent local firm. On top of
that match sit (a) a set of **stylized facts** about multinationals and trade and (b) a
**theory paper** (separate folder, `..\Orbis_DNB_Customs_Model\`).

## What we are doing next

A **working paper on the stylized facts**, built from the July-2026 document
`docs/stylized_facts_document/Multinational_Firms_and_Trade_2026-07-29.pdf`, extended
along Christian Volpe's agenda (parent-country breakdowns, more product-complexity
measures, parent × destination tables and heat maps, headquarters vs affiliates,
HS6-level shares) **and an agriculture-focused version**. The full plan, item by item,
with the script and data each item needs, is in **`docs/WORKPLAN_working_paper.md`**.

## Read in this order

| # | File | Why |
|---|---|---|
| 1 | this file | orientation |
| 2 | `docs/WP_RESULTS_2026-09-07.md` | **what came out** of Volpe's agenda (items 1a–1f, 2): results, caveats, exhibit index — the exhibits themselves are in `output/wp/` |
| 2a | `docs/WP_total_2026-09-23.pdf`, `docs/WP_sectors_2026-09-23.pdf`, `docs/WP_countries_2026-09-23.pdf` (the 09-21 versions are the old format) | the three reference documents (all goods / four sectors / nine origins) with EVERY figure, table and regression, now in the WP_draft2 format (title-case captions, short notes with a separate Source line, relabelled fragments), the numbers behind each figure next to it, no appendix; they are the place to look for relationships not used in the paper; rev. 6 adds the destination side of Fact 3 (who carries exports to the USA / China / EU-27; what US MNEs ship home) and the cross-sector summaries; Overleaf sources + zips in `output/wp/overleaf_WP_{total,sectors,countries}*`; rebuilt by `stylized_facts/python/wp_build_overleaf.py` |
| 2a' | `docs/WP_revision_interna_2026-09-18.docx` | internal review (Spanish, edited by Sebastián) of the three documents: exhibit by exhibit, what is worth showing Christian and why; the US-parent story; the proposed minimal set of 12 exhibits. Exhibit numbers = WP_total 2026-09-18 |
| 2a'' | `docs/WP_draft_2026-09-21.pdf` | **the working-paper draft for Christian** (rev. 7 after his review): every caption tagged `[Main text]` / `[Appendix]`, dollar values as annual averages, no values on figures, the new exhibits he asked for; Overleaf source in `output/wp/overleaf_WP_draft*`; `python wp_build_overleaf.py draft` |
| 2a'' (v2) | `docs/WP_draft2_2026-09-23.pdf` | **second version of the exhibit draft** (29 pp): "Main Text" and "Appendix" as two separate parts; Tables 8, 16, 24 (agro SITC), 25, 26, 27 and Figure 7 (OECD split) of the 09-21 draft moved to the appendix; Notes and Source on separate lines, each note opening with a plain description; figure-internal labels (axes, legends, panel titles) rewritten in the plotting scripts and figures regenerated; referee-facing titles; every note replaced by a one- or two-sentence note ending in a *Source:* line; internal labels inside the fragments relabelled for this document only (`D2_RELABEL`). `python wp_build_overleaf.py draft2` |
| 2a''' (latest) | `docs/WP_paper_2026-09-23.pdf`, `docs/WP_paperagro_2026-09-23.pdf` | the two papers rebuilt with the WP_draft2 conventions (same captions, short notes with a separate Source line, same main/appendix split) and plainer text; these supersede the 2026-09-22 PDFs below |
| 2a''' | `docs/WP_paper_2026-09-22.pdf` | **THE working paper** as it goes to Christian: title page with abstract, Introduction and Data written out in plain prose, the `[Main text]` exhibits of the draft in stylized-fact order with a short reading paragraph each, the `[Appendix]` ones in the appendix, and Literature / Theoretical framework / Conclusions stated but not developed. The US story is the through-line. Overleaf source in `output/wp/overleaf_WP_paper*`; `python wp_build_overleaf.py paper` |
| 2a'''' | `docs/WP_paperagro_2026-09-22.pdf` | **the agriculture-only companion** (HS 01--24, US\$78.9bn/yr): the same six facts and the same data section computed within agriculture, plus an "Inside agriculture" section (SITC divisions, HS sections, BEC end use, agro inputs, top HS6). Deliberately low-profile on the United States: no US section, no three-share exhibits, no "who carries the exports to the USA", no US home-products table; the USA appears only as one parent country among others in the rankings, and the parent x destination tables sit in the appendix. Everything is region-wide. `python wp_build_overleaf.py paperagro` |
| 2a00 (agro paper, v8 selection of event studies, 2026-12-01) | **Folder to share: `docs/notes/entrega_v8_2026-12-01/` (README in Spanish, 17 key figures, backing by topic, tables, code).** Working notes: `docs/notes/v8/LEEME_v8.md`; the team's v6 variant figures redrawn on HS 2007 in `docs/notes/v6_variant_figures_hs07/`. Every event-study figure of the v7 workbook classified by a fixed rule (`stylized_facts/python/wp_agro_v8_select.py`); the figures with a clear pattern sorted by topic in `docs/notes/v8/`; proposed story: MNE adding a destination brings new local exporters of that product to that destination (new to the product), in simple, homogeneous, low-capital products; product-cell export jumps are selection on growth; anyXL placebos fail everywhere. |
| 2a0 (agro paper, round v7 of estimates, 2026-12-01) | **Read first: `docs/notes/RESULTS_v7_2026-12-01.md`.** Everything on the HS 2007 base (`WP_HS07=1`: data/intermediate/wp_hs07, output/wp_2012_2018_hs07). Workbook `docs/notes/WP_paperagro_v7_master_estimates.xlsx` (Decision set K1-K4 at the top of Main results; sheets 10.4, 13.1-13.12, 14.1-14.4, 15.1-15.6, 16.1-16.2, 17.1-17.2 linear trends), figures `docs/notes/figures_v7/`; folder to share `docs/notes/entrega_v7_2026-12-01/` (README, workbook, record, figures, code of v4-v7; `python wp_agro_delivery.py v7`, zip beside it, not in git); spec `especificaciones_estimaciones_v7_2026-11-30.md`. K1 and K4 met, K2 and K3 not; with a cell linear trend K4 is +0.286, p 0.059 (record 7b). BICO not obtained. Text unchanged (v4). |
| 2a0 (agro paper, round v6 of estimates, 2026-11-27) | **Read first: `docs/notes/RESULTS_v6_2026-11-27.md`.** Workbook `docs/notes/WP_paperagro_v6_master_estimates.xlsx` (Primary set at the top of Main results; new sheets 10.1-12.7), figures `docs/notes/figures_v6/`; the folder to share is `docs/notes/entrega_v6_2026-11-28/` (LEEME, workbook, record, figures, code of v4-v6 in run order; rebuilt by `stylized_facts/python/wp_agro_delivery.py`, zip beside it, not in git); spec `especificaciones_estimaciones_v6_2026-11-25.md`. Core delivered, second tier not run. Text unchanged (v4). |
| 2a0 (agro paper, round v5 of estimates, 2026-11-24) | **Read first: `docs/notes/RESULTS_v5_2026-11-25.md`** (everything done in v5, all results, dead results, traps). `docs/notes/WP_paperagro_v5_master_estimates.xlsx` (start with the sheets Read me, Main results and Glossary; sheets ordered by question, v4 sheets at the end), figures in `docs/notes/figures_v5/` (1_main_figures, 2_capital_intensity, 3_after_entry; index in sheet 8.0); spec `especificaciones_estimaciones_v5_2026-11-24.md`; scripts `stylized_facts/python/wp_agro_v5_*.py`, `stylized_facts/stata/wp_agro_v5_event.do`. Text unchanged (v4). |
| 2a0 (agro paper v4) | `docs/WP_paperagro_note_v4_2026-11-23.pdf` + `docs/overleaf_projects/WP_paperagro/Note_v4.tex` (self-contained, source `docs/notes/Note_v4_source.tex`, tables in `tables/v4/`; estimates of `especificaciones_estimaciones_v4_2026-11-17.md` in `docs/notes/WP_paperagro_v4_master_estimates.xlsx`; scripts `stylized_facts/python/wp_agro_v4_*.py` and `stylized_facts/stata/wp_agro_v4_*.do`) |
| 2a0 (agro note v3) | `docs/WP_paperagro_note_v3_2026-11-03.pdf` + `docs/overleaf_projects/WP_paperagro/Note_v3.tex` (tables in `tables/v3/`, built by `wp_agro_note_v3.py`; workbook `docs/notes/WP_paperagro_v3_master_estimates.xlsx`, product classification `docs/notes/WP_paperagro_product_classification.xlsx`; Note_v3.tex is self-contained, its source is `docs/notes/Note_v3_source.tex`) | Data + stylized facts (aggregate, then by country); presence, type of production, capital intensity and distance with fixed effects added progressively |
| 2a (agro, latest) | `docs/WP_paperagro_2026-10-13.pdf` (main.tex; main-text descriptives on 2018 from `tables/agro2018`, `figures/agro2018`; appendix on 2012--2018 averages; regressions on the 2012--2018 panel; distance table with firm FE) and `docs/WP_paperagro_revised_2026-10-09.pdf` (main_revised.tex, the coauthor-style rewrite) + `docs/overleaf_projects/WP_paperagro/` | **the agriculture paper restructured after comments (2026-10-01)**: Introduction with the literature folded in; Data and Descriptive Statistics (data, sample, evolution 2012--2018, destinations, exporters by type of owner, product groups); Who Owns Agricultural Exports (LAC9 bar, parent countries split into regular countries and tax havens, large groups); Multinationals and Export Performance; Concluding Remarks with policy implications. Fact 2 (sophistication) moved to the appendix. The Overleaf folder is now the SOURCE of this paper (hand-edited, not rebuilt by `wp_build_overleaf.py`); new exhibits from `python wp_agro_paper.py` (`fig_agp_*`, `tab_agp_*`). **v2: every exhibit on 2012--2018** (`WP_YEARS=2012-2018 python wp_run_all.py 0 1a 1b 1cd 1e 1f 2 3` + `wp_agro_paper.py` -> `output/wp_2012_2018/`; then `python wp_agro_refresh_overleaf.py` copies the exhibits into the Overleaf folder without touching main.tex). Volpe-style intro/data/findings, verified literature, a short paragraph before every exhibit, regression equations in Section 4 |
| 2a (edit) | `docs/overleaf_projects/WP_<name>/` + `WP_<name>.zip` | **the editable LaTeX of the six current documents** (paper, paperagro, draft2, total, sectors, countries): one `main.tex` per document laid out for hand editing, with `figures/` and `tables/` holding only what it uses; upload the zip to Overleaf (New Project > Upload Project). Compiles to the same PDF as `docs/WP_<name>_2026-09-23.pdf`. Written by `python wp_export_overleaf.py`, which will not overwrite a folder edited by hand without `--force`. See the README in that folder |
| 2a (notes) | `docs/notes/Note_distance_regression_2026-10-05.pdf`, `docs/notes/WP_paperagro_reference_check_2026-10-05.md` | the note for Ignacio on the distance regression (the MNE level dummy is missing; with it the positive interaction disappears) and the one-by-one check of the agro paper's 30 references |
| — | both of the above need `python wp_paper_sample.py` (writes `tab_paper_sample*` for scopes `all` and `agro`) if the sample tables are missing | |
| 2b | `docs/WORKPLAN_working_paper.md` | the agenda, mapped to code and data (status column says what is done) |
| 3 | `CLAUDE.md` | technical spec: every script, every input, every column that matters, the traps |
| 4 | `stylized_facts/README.md` | the stylized-facts pipeline (Ignacio's code): figure → script → cache |
| 5 | `docs/stylized_facts_document/Multinational_Firms_and_Trade_2026-07-29.pdf` | the document the WP starts from |
| 6 | `README.md` + `data/README.md` | the matching pipeline (scripts 01–08) and the data guide, written for GitHub readers |
| 7 | `C:\Sebas BID\_Brain\P3_MNE_Trade_Model.md` | project brain: status, decisions, dead results. Authoritative on STATUS. |

## Folder map

```
Orbis_DNB_Customs_Final/
├── START_HERE.md                ← you are here
├── CLAUDE.md                    ← technical spec for this folder (scripts, inputs, columns, traps)
├── README.md                    ← GitHub-facing description of the matching + analysis pipeline
├── config/
│   ├── paths.do                 ← EVERY machine-specific path for Stata, in one place
│   └── paths.py                 ← the same for Python
├── src/                         ← Sebastián's pipeline, numbered in run order
│   ├── 00–04   matching (Stata + Python fuzzy match + AI review)
│   ├── 05–08   descriptive stats, main analysis, agro analysis, agro policy report
│   ├── 09–14   destination of MNE exports, conduit/ultimate parent, Fact-5 FE test, Cov(θ,S)
│   └── helpers/  small utilities (WITS RCA download). NB: never name a folder `aux`, `con`, `nul`, `prn` — Windows reserved names, git cannot open them
├── stylized_facts/              ← Ignacio's pipeline behind the July-2026 document
│   ├── README.md                ← figure/table → script → inputs → outputs; how to run it HERE
│   ├── stata/                   ← 00_master, 01_setup, 10–40 (Part-0 build, determinants, effects, summary)
│   └── python/                  ← sf1…sf6 (the six facts), nsf_* (network facts), sf_explore_* (exploration)
├── docs/
│   ├── WORKPLAN_working_paper.md        ← Volpe's agenda → where to add code
│   ├── stylized_facts_document/         ← the July-2026 PDF (source .tex lives in Ignacio's Overleaf)
│   ├── exploration_2026-05/             ← Sebastián's May-2026 exploration document (.tex)
│   └── agro/                            ← March-2026 agro results PDF
├── data/
│   ├── README.md                ← data guide (+ §10 "where the files live on this machine")
│   ├── raw/                     ← the SMALL inputs, copied here (product characteristics, gravity, concordances…)
│   └── intermediate/v4_cubes/   ← the four aggregate cubes collapsed_{oy,ody,opy,odpy}.dta (456 MB, copied);
│                                   the firm-level cubes (13 GB each) stay in ..\Orbis_DNB_Customs\Claude\Data\Intermediate_v4
├── output/                      ← not in git
│   ├── tables/                  ← cubes + CSVs produced by scripts 09–14 (see CLAUDE.md §4.3)
│   ├── legacy_v4_2026-05/       ← Sebastián's May-2026 figures/regressions (the exploration document's exhibits)
│   ├── agro_legacy/             ← March-2026 agro figures, tables, policy-report exhibits
│   └── logs/
└── archive/                     ← not in git; nothing here is needed to run anything
    ├── README.md                ← manifest: what each legacy file is and where its logic lives now
    ├── legacy_dofiles/          ← the pre-repo .do/.py files from ..\Orbis_DNB_Customs
    ├── legacy_outputs/          ← two descriptive-stats workbooks
    └── Github_nested_clone_redundant_2026-09-03/   ← see "Git" below; safe to delete
```

## Tools on this machine (verified 2026-09-03)

- Stata 18 MP at `C:\Program Files\Stata18\StataMP-64.exe` (batch mode: `/e do script.do`).
- Python 3.10.11 with pandas 2.1.4, pyarrow 23, pyreadstat, statsmodels 0.14.6, matplotlib 3.10, **pyfixest 0.50.1**.
- MiKTeX (pdflatex) installed.
- Disk C: had 103 GB free. The two largest inputs (20 GB base, 48 GB Orbis/D&B merge) stay where they are.

## Git — state after the 2026-09-03 reorganisation

- The outer folder's `main` now **is** GitHub's `main` (commit `249c6e4`) and tracks `origin/main`.
  The previous local-only, diverged history is preserved under the tag
  `archive-outer-local-history-2026-09-03` (same file contents, different commits).
- The nested `Github/` clone that used to be the "true" repo is redundant and was moved to
  `archive/Github_nested_clone_redundant_2026-09-03/`. Delete it when convenient.
- Everything added on 2026-09-03 (`stylized_facts/`, `config/`, `docs/`, `CLAUDE.md`,
  this file, the README structure block, the `.gitignore` additions) was committed and
  pushed the same day. Data files are gitignored by extension, so a plain `git add -A`
  picks up code and documentation only. Commit and push from THIS folder.

## The three traps a newcomer hits first

1. **Two MNE conventions coexist.** `src/05–14` count a matched firm with no recorded
   parent country as *neither* foreign nor domestic (it is only in `MNE_total`).
   The stylized-facts pipeline (post-2026-05-23) counts it as **foreign**
   (`MNE_ext = MNE_total − MNE_dom`) and **drops Ecuador** (nine origins). Numbers from
   the two pipelines are not directly comparable. Details in `CLAUDE.md` §3.
2. **Ignacio's code points at his machine** (`D:\MNEs_Trade`, parquet copies of the
   base, an Overleaf folder in his Dropbox). Nothing in `stylized_facts/` runs here until
   the paths in `stata/01_setup.do` and `python/_common.py` are redirected — see
   `stylized_facts/README.md` §4. Do not edit his files blindly; the plan there says
   exactly which lines.
3. **Read the 20 GB base once, keep a cube.** Every fact in the document is computed
   from a small cube built in one chunked pass over the base. Volpe's new items (parent ×
   destination × product) need ONE new cube — `docs/WORKPLAN_working_paper.md` §0
   specifies it. Do not write six scripts that each re-read 20 GB.
