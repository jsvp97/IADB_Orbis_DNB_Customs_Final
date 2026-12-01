"""Builds the v8 folder to share: docs/notes/entrega_v8_2026-12-01/ (and a zip beside it, not in git).

  README.md              the summary (written by hand in docs/notes/v8/ENTREGA_README_v8.md and copied here)
  1_figuras_clave/       the figures behind each claim, numbered in the order of the story (list KEY below)
  2_respaldo_por_tema/   every figure of the current designs (v6, v6x, v7, v7lt) that the v8 rule selects for an outcome used in the
                         story (RELEVANT below), by topic; plus 11_placebos with the placebos of those designs and their verdict
  3_tablas/              v8_event_study_selection.xlsx (every series and its class) and v8_every_series.csv
  4_codigo/              wp_agro_v8_select.py, wp_agro_v8_v6x_figures.py, this file, and the team's plot_v6_variants.py

Outcomes left out of 2_respaldo on purpose (they appear in the tables): product-cell ln X and ln XL (the g - 3 placebo rises as much:
selection on growth), anyXL (placebos fail), survival share (only with R(g), not with R+(g)), exits, the ring (weak), design v5
(superseded control rule), the pre-entry trend pt (fails its checks), mechanical outcomes.
Run after wp_agro_v8_v6x_figures.py and wp_agro_v8_select.py:  python wp_agro_v8_delivery.py
"""
import shutil
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(r"C:\Sebas BID\Orbis_DNB_Customs_Final")
NOTES = ROOT / "docs" / "notes"
V8 = NOTES / "v8"
OUT = NOTES / "entrega_v8_2026-12-01"
F7 = NOTES / "figures_v7"
V6X = NOTES / "v6_variant_figures_hs07"

KEY = [
    ("01_destino_todos_los_resultados", F7 / "variants" / "v7_ev_B_all_e.png"),
    ("02_destino_placebo_contra_evento_real", F7 / "variants" / "v7_ev_B_all_f.png"),
    ("03_destino_K4_demanda_por_capitulo_EV6c", F7 / "all_event_studies" / "16.1_fixed_effects" / "16_1_00_R_g_main_EV6c_CL_B_ols.png"),
    ("04_destino_tres_juegos_de_efectos_fijos", F7 / "v7_fig4_destination_pattern.png"),
    ("05_destino_segun_tipo_de_destino", F7 / "v7_fig5_destination_types.png"),
    ("06_destino_diseno_v6_paneles_A_a_D", V6X / "v6x_fig07_destination_panels_A_to_D.png"),
    ("07_destino_por_cohorte", V6X / "v6x_fig15_destination_by_cohort.png"),
    ("08_destino_por_grupo_nuevos_exportadores", F7 / "variants" / "v7_ev_B_NEWL_g.png"),
    ("09_destino_por_grupo_numero_de_exportadores", F7 / "variants" / "v7_ev_B_lnNL_g.png"),
    ("10_producto_todos_los_resultados_v6", V6X / "v6x_fig01_product_all_outcomes.png"),
    ("11_producto_y_destino_placebo_v6", V6X / "v6x_fig16_placebo_against_real_event.png"),
    ("12_producto_nuevos_exportadores_inferencia_y_PPML", V6X / "v6x_fig14_product_NEWL_inference_and_ppml.png"),
    ("13_producto_PPML_regla_simetrica_v7", F7 / "all_event_studies" / "14.1" / "14_1_02_R_g_PPML_EV2_CL_op_ppml.png"),
    ("14_producto_todos_los_resultados_v7", F7 / "variants" / "v7_ev_A_all_e.png"),
    ("15_producto_placebo_contra_evento_real_v7", F7 / "variants" / "v7_ev_A_all_f.png"),
    ("16_segunda_y_ultima_MNE", F7 / "v7_fig6_second_and_last_MNE.png"),
    ("17_tendencia_lineal", F7 / "v7_fig8_linear_trends.png"),
]

RELEVANT = {
    "B": ("New local exporters", "New local exporters new to the product", "New local exporters, expansion event",
          "New local exporters by destination, EV6", "New local exporters by destination, EV6c", "ln number of local exporters",
          "Number of local exporters", "ln exports of all firms", "K4: new local exporters, destination cells, EV6c"),
    "A": ("New local exporters", "New local exporters (PPML)", "Number of local exporters (PPML)", "ln number of local exporters",
          "New local exporters without doubtful cases", "Product cells: new local exporters by entry cohort",
          "K2: new local exporters, product cells, R+(g)", "T5: new local exporters, product cells, R(g)",
          "Last MNE leaves: ln exports of local firms"),
}
CURRENT = ("v6", "v6x", "v7", "v7lt")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for x in OUT.iterdir():
        shutil.rmtree(x) if x.is_dir() else x.unlink()
    shutil.copy2(V8 / "ENTREGA_README_v8.md", OUT / "README.md")
    k = OUT / "1_figuras_clave"
    k.mkdir()
    for name, src in KEY:
        if not src.exists():
            raise FileNotFoundError(src)
        shutil.copy2(src, k / f"{name}.png")
        pdf = src.with_suffix(".pdf")
        if pdf.exists():
            shutil.copy2(pdf, k / f"{name}.pdf")

    u = pd.read_csv(V8 / "v8_every_series.csv", keep_default_na=False, na_values=[""])
    figs = pd.read_excel(V8 / "v8_event_study_selection.xlsx", sheet_name="Figures")
    src = dict(zip(figs["Figure file"] + "|" + figs["Folder"], figs["Source"]))
    rel = u[u["story"] & u["design"].isin(CURRENT)].copy()
    rel = rel[[o in RELEVANT.get(lv, ()) or (o == "ln exports of local firms" and "last" in f.lower())
               for o, lv, f in zip(rel["outcome"], rel["level"], rel["Figure file"])]]
    r = OUT / "2_respaldo_por_tema"
    n = 0
    for (stem, folder, topic), g in rel.groupby(["Figure file", "Folder", "topic"]):
        if topic.startswith("10_") and not ("main" in stem or "fig8" in stem):
            continue  # trend versions: keep the main estimations only
        cl = "A" if (g["cls"] == "strong").any() else "B"
        d = r / topic
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src[f"{stem}|{folder}"], d / f"{cl}_{g['design'].iloc[0]}_{stem}.png")
        n += 1
    plc = figs[figs["Topics"].fillna("").str.contains("11_placebos") & figs["Design"].isin(CURRENT)]
    d = r / "11_placebos"
    d.mkdir(parents=True, exist_ok=True)
    for _, x in plc.iterrows():
        verdict = "PATRON" if x["Placebo alert"] else "NULO"
        shutil.copy2(x["Source"], d / f"{verdict}_{x['Design']}_{x['Figure file']}.png")
    t = OUT / "3_tablas"
    t.mkdir()
    for f in ("v8_event_study_selection.xlsx", "v8_every_series.csv"):
        shutil.copy2(V8 / f, t / f)
    c = OUT / "4_codigo"
    c.mkdir()
    py = ROOT / "stylized_facts" / "python"
    for f in ("wp_agro_v8_select.py", "wp_agro_v8_v6x_figures.py", "wp_agro_v8_delivery.py"):
        shutil.copy2(py / f, c / f)
    shutil.copy2(NOTES / "v6_variant_figures" / "plot_v6_variants.py", c / "plot_v6_variants_original_equipo.py")

    z = NOTES / f"{OUT.name}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(OUT.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(NOTES))
    files = [f for f in OUT.rglob("*") if f.is_file()]
    print(f"{OUT}: {len(files)} files ({sum(f.stat().st_size for f in files) / 1e6:.1f} MB); key {len(KEY)}, backing {n}, "
          f"placebos {len(plc)}; zip {z.stat().st_size / 1e6:.1f} MB")
    for p in sorted(r.iterdir()):
        print(f"  {p.name}: {len(list(p.glob('*.png')))}")


if __name__ == "__main__":
    main()
