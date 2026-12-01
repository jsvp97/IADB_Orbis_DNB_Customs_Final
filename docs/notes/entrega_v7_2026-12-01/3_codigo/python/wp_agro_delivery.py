"""
wp_agro_delivery.py  --  arma la carpeta de entrega de una ronda del paper agro (2026-11-28; ronda v7 2026-12-01)
================================================================================================================

    python wp_agro_delivery.py            (ronda v7, la ultima)
    python wp_agro_delivery.py v6         (ronda v6)

Copia en docs/notes/entrega_<ronda>_<fecha>/ el workbook, el registro de resultados, las figuras y el codigo de las rondas
(solo scripts: ningun dato, archivo intermedio ni salida), y deja un zip con todo al lado. Los textos LEEME.md y 3_codigo/README.md
se escriben a mano en la carpeta y este script no los toca. El codigo se copia plano (python/, stata/, config/, src/) para que corra
igual que en el repositorio: los scripts se importan entre si y wp_common.py busca config/paths.py una carpeta arriba.
"""
from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = ROOT / "stylized_facts" / "python"
DO = ROOT / "stylized_facts" / "stata"
NOTES = ROOT / "docs" / "notes"

BASE_PY = ["_common.py", "wp_common.py", "wp_agro_croptype.py", "wp_agro_capital.py", "wp_agro_classification.py", "wp_agro_paper.py",
           "wp_agro_note_v3.py",
           "wp_agro_v4_data.py", "wp_agro_v4_est.py", "wp_agro_v4_workbook.py", "wp_agro_v4_exhibits.py", "wp_agro_v4_paper.py",
           "wp_agro_v5_data.py", "wp_agro_v5_data2.py", "wp_agro_v5_est.py", "wp_agro_v5_est2.py", "wp_agro_v5_events.py",
           "wp_agro_v5_match.py", "wp_agro_v5_labels.py", "wp_agro_v5_workbook.py",
           "wp_agro_v6_answers.py", "wp_agro_v6_data.py", "wp_agro_v6_events.py", "wp_agro_v6_est.py", "wp_agro_v6_workbook.py"]
ROUNDS = {
    "v6": dict(out="entrega_v6_2026-11-28", results=["WP_paperagro_v6_master_estimates.xlsx", "RESULTS_v6_2026-11-27.md"], figures="figures_v6",
               py=BASE_PY, do=["wp_agro_v4_event.do", "wp_agro_v4_ppml.do", "wp_agro_v5_event.do", "wp_agro_v6_event.do"], src=[]),
    "v7": dict(out="entrega_v7_2026-12-01", results=["WP_paperagro_v7_master_estimates.xlsx", "RESULTS_v7_2026-12-01.md"], figures="figures_v7",
               py=BASE_PY + ["wp_agro_v7_hs07.py", "wp_agro_v7_classes.py", "wp_agro_v7_events.py", "wp_agro_v7_est.py", "wp_agro_v7_workbook.py",
                             "wp_agro_delivery.py"],
               do=["wp_agro_v4_event.do", "wp_agro_v4_ppml.do", "wp_agro_v5_event.do", "wp_agro_v6_event.do", "wp_agro_v7_event.do"],
               src=["17_wp_extract_activity_codes.do"]),
}


def build(r: str) -> None:
    R = ROUNDS[r]
    out = NOTES / R["out"]
    hand = {out / ("README.md" if r == "v7" else "LEEME.md"), out / "3_codigo" / "README.md"}
    for sub in ["1_resultados", "3_codigo/python", "3_codigo/stata", "3_codigo/config", "3_codigo/src"]:
        d = out / sub
        if d.exists():
            for f in d.iterdir():
                if f.is_file() and f not in hand:
                    f.unlink()
    (out / "1_resultados").mkdir(parents=True, exist_ok=True)
    for f in R["results"]:
        shutil.copy2(NOTES / f, out / "1_resultados" / f)
    fig = out / "2_figuras"
    if fig.exists():
        shutil.rmtree(fig)
    shutil.copytree(NOTES / R["figures"], fig, ignore=shutil.ignore_patterns("*.tmp"))
    for name, src, dst in [(n, PY, "python") for n in R["py"]] + [(n, DO, "stata") for n in R["do"]] + \
                          [(n, ROOT / "src", "src") for n in R["src"]] + [("paths.py", ROOT / "config", "config")]:
        (out / "3_codigo" / dst).mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / name, out / "3_codigo" / dst / name)
    missing = [p for p in hand if not p.exists()]
    if missing:
        print("faltan los textos escritos a mano:", *missing, sep="\n  ")
    z = out.with_suffix(".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                zf.write(f, Path(out.name) / f.relative_to(out))
    n = sum(1 for f in out.rglob("*") if f.is_file())
    print(f"{out}: {n} archivos; {z.name}: {z.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "v7")
