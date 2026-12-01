"""
wp_agro_v7_hs07.py  --  round v7, V7-00 panel A: check of the HS revision by origin and year and the HS 2007 map
================================================================================================================

    python wp_agro_v7_hs07.py        (about 2 minutes; reads data/intermediate/wp/fdpy_base.parquet)

The export base comes harmonized in HS 2007 (column hs07_6d). This script checks it by origin and year and writes the map
that wp_common.to_hs2007 applies when WP_HS07=1 (especificaciones_estimaciones_v7_2026-11-30, Part A, step 1).

Code sets, from the UNSD tables (data/raw/unsd: HS 2017 x HS 2007 and HS 2017 x HS 2012; data/raw/external/v7_downloads/
unsd: HS 2012 x HS 2007, downloaded 2026-11-30):
  S07  HS 2007 lines             S12  HS 2012 lines             S17  HS 2017 lines
  exclusive to HS 2007 = S07 minus S12  (exist in HS 2007 and not in HS 2012)
  later code           = not in S07, in S12 or S17 (created in HS 2012 or HS 2017); "only HS 2017" = in S17 only
  unknown              = in no revision (kept as reported)

Indicators by origin and year: (i) codes exclusive to HS 2007, number and value; (ii) later codes, number, rows and share in
the agricultural value (HS 2007 chapters 01-24 of the reported code) of the origin-year, and those that exist only in
HS 2017. Cases (mutually exclusive):
  HS 2007    later codes < 1 percent of the agricultural value (or none): data kept; each later code taken to HS 2007
  later      later >= 1 percent and no code exclusive to HS 2007: every code read in that revision (HS 2017 if there are
             codes that exist only in HS 2017, else HS 2012) and taken backward to HS 2007
  mixed      later >= 1 percent and codes exclusive to HS 2007: code by code, the later codes taken backward
No code is converted forward. Backward conversion uses the UNSD CONVERSION sheets (each newer code -> one HS 2007 code).
The Uruguay 2016-2018 shifted codes are corrected first (wp_common.fix_shifted_codes), as before.

Outputs (data/intermediate/wp_hs07/):
  hs07_map.parquet       country_orig, year, code (reported, after the URY fix), hs07, how
  hs07_check.parquet     origin x year table of the check (all years; the workbook shows 2012-2018, nine origins)
  hs07_converted.parquet the codes converted, with value and rows, by origin and year
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.pop("WP_YEARS", None)          # the check covers every year; the workbook keeps 2012-2018
import wp_common as W  # noqa: E402

OUT = W.INT / "wp_hs07"
OUT.mkdir(parents=True, exist_ok=True)


def _sheet(path: Path, kind: str) -> pd.DataFrame:
    x = pd.read_excel(path, sheet_name=None, dtype=str)
    s = x[[k for k in x if k.startswith(kind)][0]].dropna(axis=1, how="all")
    return s


def tables() -> dict:
    """Code sets and the two backward conversions (HS 2012 -> HS 2007, HS 2017 -> HS 2007)."""
    c17_07 = W.hs_correlation(2007)                         # h17, old (HS 2007), rel
    c17_12 = W.hs_correlation(2012)
    cv17 = _sheet(W.UNSD / "HS2017toHS2007ConversionAndCorrelationTables.xlsx", "Conversion")
    cv17 = cv17.iloc[:, :2]
    cv17.columns = ["new", "hs07"]
    cv17 = cv17[cv17["new"].str.fullmatch(r"\d{6}", na=False)]
    cr12 = pd.read_csv(W.UNSD7 / "HS2012toHS2007_correlation.csv", dtype=str, skiprows=3, header=None,
                       names=["h12", "ex", "h07", "rel"])
    cv12 = pd.read_csv(W.UNSD7 / "HS2012toHS2007_conversion.csv", dtype=str, skiprows=3, header=None, names=["new", "hs07"])
    cr12 = cr12[cr12["h12"].str.fullmatch(r"\d{6}", na=False)]
    cv12 = cv12[cv12["new"].str.fullmatch(r"\d{6}", na=False)]
    S07 = set(c17_07["old"]) | set(cr12["h07"])
    S12 = set(c17_12["old"]) | set(cr12["h12"])
    S17 = set(c17_07["h17"]) | set(c17_12["h17"])
    return dict(S07=S07, S12=S12, S17=S17, cv12=dict(zip(cv12["new"], cv12["hs07"])),
                cv17=dict(zip(cv17["new"], cv17["hs07"])))


def check(d: pd.DataFrame, T: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    S07, S12, S17 = T["S07"], T["S12"], T["S17"]
    g = d.groupby(["country_orig", "year", "hs07_6d"], as_index=False).agg(value=("value_fob", "sum"), rows=("value_fob", "size"))
    c = g["hs07_6d"]
    g["in07"], g["in12"], g["in17"] = c.isin(S07), c.isin(S12), c.isin(S17)
    g["excl07"] = g["in07"] & ~g["in12"]
    g["later"] = ~g["in07"] & (g["in12"] | g["in17"])
    g["only17"] = g["in17"] & ~g["in12"] & ~g["in07"]
    g["unknown"] = ~(g["in07"] | g["in12"] | g["in17"])
    g["agro"] = W.hs2_of(c).between(1, 24)
    rows = []
    for (o, y), s in g.groupby(["country_orig", "year"]):
        agv = s.loc[s["agro"], "value"].sum()
        lat = s[s["later"]]
        sh = lat.loc[lat["agro"], "value"].sum() / agv if agv > 0 else 0.0
        ex = s[s["excl07"]]
        if sh < 0.01:
            case = "HS 2007"
        elif len(ex) == 0:
            case = "later revision"
        else:
            case = "mixed"
        rev = 2017 if s["only17"].any() else 2012
        rows.append(dict(country_orig=o, year=int(y), n_codes=len(s), value=s["value"].sum(), agro_value=agv,
                         n_excl07=len(ex), value_excl07=ex["value"].sum(),
                         n_later=len(lat), rows_later=int(lat["rows"].sum()), value_later=lat["value"].sum(),
                         share_later_agro=sh, n_only17=int(s["only17"].sum()),
                         share_only17_agro=(s.loc[s["only17"] & s["agro"], "value"].sum() / agv if agv > 0 else 0.0),
                         n_unknown=int(s["unknown"].sum()), value_unknown=s.loc[s["unknown"], "value"].sum(),
                         case=case, read_as=(f"HS {rev}" if case == "later revision" else "")))
    return pd.DataFrame(rows), g


def build_map(g: pd.DataFrame, chk: pd.DataFrame, T: dict) -> pd.DataFrame:
    cv12, cv17 = T["cv12"], T["cv17"]
    cases = {(o, y): (c, r) for o, y, c, r in zip(chk["country_orig"], chk["year"], chk["case"], chk["read_as"])}

    def back(code: str, prefer: int | None):
        order = [prefer] if prefer else []
        order += [r for r in (2012, 2017) if r not in order]
        for r in order:
            t = cv12 if r == 2012 else cv17
            if code in t:
                return t[code], f"HS {r} code taken backward to HS 2007"
        return code, "kept (no conversion found)"

    out = []
    for o, y, code, later, in07, in12, in17 in zip(g["country_orig"], g["year"], g["hs07_6d"], g["later"], g["in07"],
                                                    g["in12"], g["in17"]):
        case, read_as = cases[(o, int(y))]
        if case == "later revision":
            rev = int(read_as[-4:])
            if (rev == 2017 and in17) or (rev == 2012 and in12):
                h, how = back(code, rev)
                how = f"origin-year read in HS {rev}: " + how
            elif later:
                h, how = back(code, None)
            else:
                h, how = code, "HS 2007 code kept"
        elif later:
            pref = 2012 if in12 else 2017
            h, how = back(code, pref)
        else:
            h, how = code, ("HS 2007 code kept" if in07 else "code in no HS revision, kept")
        out.append((o, int(y), code, h, how))
    return pd.DataFrame(out, columns=["country_orig", "year", "code", "hs07", "how"])


def main() -> None:
    d = W.fix_shifted_codes(pd.read_parquet(W.FDPY_PQ, columns=["country_orig", "year", "hs07_6d", "value_fob"]))
    d["year"] = pd.to_numeric(d["year"], errors="coerce").astype(int)
    T = tables()
    print(f"code sets: HS 2007 {len(T['S07']):,}, HS 2012 {len(T['S12']):,}, HS 2017 {len(T['S17']):,}; "
          f"conversions HS12->07 {len(T['cv12']):,}, HS17->07 {len(T['cv17']):,}")
    chk, g = check(d, T)
    m = build_map(g, chk, T)
    conv = g.merge(m, left_on=["country_orig", "year", "hs07_6d"], right_on=["country_orig", "year", "code"])
    conv = conv[conv["code"] != conv["hs07"]][["country_orig", "year", "code", "hs07", "how", "value", "rows"]]
    cv = conv.groupby(["country_orig", "year"]).agg(n_converted=("code", "size"), value_converted=("value", "sum"))
    chk = chk.merge(cv, on=["country_orig", "year"], how="left").fillna({"n_converted": 0, "value_converted": 0.0})
    chk["share_converted"] = chk["value_converted"] / chk["value"]
    m.to_parquet(OUT / "hs07_map.parquet", index=False)
    chk.to_parquet(OUT / "hs07_check.parquet", index=False)
    conv.to_parquet(OUT / "hs07_converted.parquet", index=False)
    w = chk[chk["year"].between(2012, 2018) & ~chk["country_orig"].isin(W.EXCLUDED_ORIGINS_SF)]
    pd.set_option("display.width", 250)
    print(w[["country_orig", "year", "n_excl07", "value_excl07", "n_later", "rows_later", "share_later_agro", "n_only17",
             "share_only17_agro", "n_unknown", "case", "read_as", "n_converted", "share_converted"]].to_string(index=False))
    print(w["case"].value_counts().to_string())


if __name__ == "__main__":
    main()
