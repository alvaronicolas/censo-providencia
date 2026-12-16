"""Construye los GeoJSON del mapa de Providencia a partir de la cartografía Censo 2024 (INE).

Uso: python3 -I build_data.py <carpeta_parquet> <carpeta_salida>
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

m = gpd.read_parquet(src / "Cartografia_censo2024_R13_Manzanas.parquet")
com = gpd.read_parquet(src / "Cartografia_censo2024_R13_Comunal.parquet")

# Universo de referencia: manzanas urbanas del Gran Santiago
gs = m[m["LOCALIDAD"] == "GRAN SANTIAGO"].copy()

def safe_div(a, b):
    a = a.astype(float); b = b.astype(float)
    return np.where(b > 0, a / b, np.nan)

edu_tot = (gs["n_cine_nunca_curso_primera_infancia"].fillna(0) + gs["n_cine_primaria"].fillna(0)
           + gs["n_cine_secundaria"].fillna(0) + gs["n_cine_terciaria_maestria_doctorado"].fillna(0)
           + gs["n_cine_especial_diferencial"].fillna(0))
transp_cols = [c for c in gs.columns if c.startswith("n_transporte_")]
transp_tot = gs[transp_cols].fillna(0).sum(axis=1)

gs["escolaridad"] = gs["prom_escolaridad18"].where(gs["prom_escolaridad18"] > 0)
gs["pct_terciaria"] = safe_div(gs["n_cine_terciaria_maestria_doctorado"], edu_tot)
gs["pct_prof"] = safe_div(gs["n_ciuo_1"].fillna(0) + gs["n_ciuo_2"].fillna(0), gs["n_ocupado"])
gs["pct_auto"] = safe_div(gs["n_transporte_auto"], transp_tot)
gs["pct_hacin"] = safe_div(gs["n_viv_hacinadas"], gs["n_vp_ocupada"])

MIN_PER, MIN_HOG = 10, 5
valid = (gs["n_per"] >= MIN_PER) & (gs["n_hog"] >= MIN_HOG)
comps = {"escolaridad": 1, "pct_terciaria": 1, "pct_prof": 1, "pct_auto": 1, "pct_hacin": -1}
z = pd.DataFrame(index=gs.index)
for c, sign in comps.items():
    v = gs.loc[valid, c]
    z[c] = sign * (gs[c] - v.mean()) / v.std()
gs["ise_raw"] = z.mean(axis=1, skipna=True).where(valid & (z.notna().sum(axis=1) >= 4))
# Percentil ponderado por población dentro del Gran Santiago
ref = gs.loc[gs["ise_raw"].notna(), ["ise_raw", "n_per"]].sort_values("ise_raw")
cum = ref["n_per"].cumsum() / ref["n_per"].sum()
gs["ise_pct"] = np.interp(gs["ise_raw"], ref["ise_raw"].values, cum.values * 100)
gs.loc[gs["ise_raw"].isna(), "ise_pct"] = np.nan

COMUNAS = {13123: "Providencia", 13101: "Santiago", 13127: "Recoleta", 13132: "Vitacura",
           13114: "Las Condes", 13113: "La Reina", 13120: "Ñuñoa"}

com_sel = com[com["CUT"].astype(int).isin(COMUNAS)].copy()
com_sel["cut"] = com_sel["CUT"].astype(int).astype(str)
com_sel["nombre"] = com_sel["CUT"].astype(int).map(COMUNAS)
com_sel["area_ha"] = (com_sel.to_crs(32719).area / 10_000).round(1)
com_sel = com_sel.to_crs(4326)
com_sel["geometry"] = com_sel.geometry.simplify(0.00003, preserve_topology=True)
com_sel[["cut", "nombre", "area_ha", com_sel.geometry.name]].to_file(
    out / "comunas.geojson", driver="GeoJSON", COORDINATE_PRECISION=6)

resumen = {}
for cut, nombre in COMUNAS.items():
    p = gs[gs["CUT"] == cut].copy()
    p["area_ha"] = p.to_crs(32719).area / 10_000
    p["densidad"] = np.where(p["area_ha"] > 0, p["n_per"] / p["area_ha"], np.nan)
    keep = {
        "id": p["MANZENT"].astype("int64").astype(str),
        "comuna": nombre,
        "distrito": p["DISTRITO"].str.title(),
        "per": p["n_per"].fillna(0).astype(int),
        "hog": p["n_hog"].fillna(0).astype(int),
        "viv": p["n_vp"].fillna(0).astype(int),
        "ha": p["area_ha"].round(2),
        "dens": p["densidad"].round(0),
        "esc": p["escolaridad"].round(1),
        "ter": (p["pct_terciaria"] * 100).round(0),
        "prof": (p["pct_prof"] * 100).round(0),
        "auto": (p["pct_auto"] * 100).round(0),
        "hac": (p["pct_hacin"] * 100).round(1),
        "ise": p["ise_pct"].round(0),
        "edad": p["prom_edad"].round(1),
    }
    outg = gpd.GeoDataFrame(pd.DataFrame(keep), geometry=p.geometry.values, crs=p.crs).to_crs(4326)
    outg["geometry"] = outg.geometry.simplify(0.000005, preserve_topology=True)
    outg.to_file(out / f"manzanas_{cut}.geojson", driver="GeoJSON", COORDINATE_PRECISION=6)

    pop = int(p["n_per"].sum())
    area_com = float(com_sel.loc[com_sel["cut"] == str(cut), "area_ha"].iloc[0])
    pp = p[p["ise_pct"].notna()]
    resumen[str(cut)] = {
        "nombre": nombre,
        "poblacion": pop,
        "manzanas": int(len(p)),
        "area_comuna_ha": area_com,
        "densidad_bruta": round(pop / area_com, 1),
        "densidad_mediana_manzana": float(np.nanmedian(p.loc[p["n_per"] > 0, "densidad"]).round(0)),
        "ise_promedio_ponderado": float(np.round(np.average(pp["ise_pct"], weights=pp["n_per"]), 0)),
        "pob_con_ise": int(pp["n_per"].sum()),
    }

(out / "resumen.json").write_text(json.dumps({"min_per": MIN_PER, "min_hog": MIN_HOG, "comunas": resumen},
                                             ensure_ascii=False, indent=1))
print(json.dumps(resumen, ensure_ascii=False, indent=1))
