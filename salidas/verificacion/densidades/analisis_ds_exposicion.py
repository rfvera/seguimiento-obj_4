#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analisis del cruce entre capacidad productiva autorizada (DS) y exposicion
de centros salmoneros por zona de macrofauna - IFOP Seguimiento / objetivo_4.

Scripts fuente (no modificados): los CSV bajo salidas/verificacion/.
Salidas: tablas impresas a stdout y archivos CSV en salidas/verificacion/densidades/analisis_cruce/.
"""

import os
import pandas as pd
import numpy as np
from scipy import stats

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
DEN = os.path.join(BASE, "salidas", "verificacion", "densidades")
OUT = os.path.join(DEN, "analisis_cruce")
os.makedirs(OUT, exist_ok=True)

# ---------------- Carga de datos ----------------
exp = pd.read_csv(os.path.join(BASE, "salidas", "verificacion", "exposicion_acs_zona.csv"))
ds_zona = pd.read_csv(os.path.join(DEN, "ds_peces_biomasa_por_periodo_zona.csv"))
ds_acs = pd.read_csv(os.path.join(DEN, "ds_peces_biomasa_por_periodo_acs.csv"))
ds_tit = pd.read_csv(os.path.join(DEN, "ds_peces_biomasa_por_periodo_titular.csv"))
prs_res = pd.read_csv(os.path.join(DEN, "prs_resumen_por_periodo.csv"))
prs_acs = pd.read_csv(os.path.join(DEN, "prs_limites_por_periodo_acs.csv"))
cobertura = pd.read_csv(os.path.join(DEN, "ds_cobertura_centros.csv"))
valid = pd.read_csv(os.path.join(DEN, "validacion_densidades.csv"))
centros = pd.read_csv(os.path.join(BASE, "salidas", "verificacion", "centros_salmon_acs_zona.csv"))

print("=" * 90)
print("ANALISIS CRUCE DS vs EXPOSICION - IFOP objetivo_4")
print("Periodos analizados: 2025-11 y 2026-05")
print("=" * 90)

# ---------------- E. Calidad de datos ----------------
print("\n### E. CALIDAD DE DATOS Y VACIOS ###")
print(f"Fila validacion: centros_unicos_codigo={valid.loc[valid.chequeo=='centros_unico_codigo','valor'].iloc[0]}")
print(f"DS registros extraidos={valid.loc[valid.chequeo=='ds_registros_extraidos','valor'].iloc[0]}")
print(f"DS cruzados con tabla centros={valid.loc[valid.chequeo=='ds_cruzados_tabla_centros','valor'].iloc[0]}")
print(f"DS sin match={valid.loc[valid.chequeo=='ds_sin_match','valor'].iloc[0]}: {valid.loc[valid.chequeo=='ds_sin_match','detalle'].iloc[0]}")
print(f"DS duplicados periodo-codigo={valid.loc[valid.chequeo=='ds_duplicados_periodo_codigo','valor'].iloc[0]}: {valid.loc[valid.chequeo=='ds_duplicados_periodo_codigo','detalle'].iloc[0]}")
print(f"PRS informes={valid.loc[valid.chequeo=='prs_informes','valor'].iloc[0]}")
print(f"PRS sin pct o peces={valid.loc[valid.chequeo=='prs_sin_pct_o_peces','valor'].iloc[0]}")
print(f"PRS oct coincide auditoria={valid.loc[valid.chequeo=='prs_oct_coincide_auditoria','valor'].iloc[0]}")

print("\n--- Cobertura de centros (sin informe DS) ---")
cov = cobertura[cobertura.tiene_ds == "no"]
print(f"Centros expuestos sin informe DS: {len(cov)}")
print(cov.groupby("zona_mf").size().sort_values(ascending=False).to_string())

centros_sin_ds_zona = cov.groupby("zona_mf").agg(
    n_centros_sin_ds=("codigo_centro", "count"),
    centros_sin_ds=("codigo_centro", lambda s: sorted(s.astype(str).tolist()))
).sort_values("n_centros_sin_ds", ascending=False)
centros_sin_ds_zona.to_csv(os.path.join(OUT, "centros_sin_ds_por_zona.csv"))

print("\n--- Duplicado 110928 (IT 271 y IT 272) ---")
dupl = ds_centros_cruzados_raw = pd.read_csv(os.path.join(DEN, "ds_centros_cruzados.csv"), dtype=str)
dup110928 = dupl[dupl.codigo_centro == "110928"]
print(dup110928[["periodo", "it", "codigo_centro", "especie", "peces_a_sembrar", "biomasa_ciclo_t", "duplicado", "archivo"]].to_string(index=False))

# ---------------- A. Por zona (2026-05) ----------------
print("\n" + "=" * 90)
print("A. POR ZONA - periodo 2026-05")
print("=" * 90)

ds_26 = ds_zona[ds_zona.periodo == "2026-05"].copy()
exp_26 = exp.copy()

# Merge zona: DS con exposicion
m_zona = ds_26.merge(exp_26, on="zona_mf", how="outer", suffixes=("_ds", "_exp"))
print("\nZonas con DS en 2026-05:", ds_26.zona_mf.tolist())
print("Zonas en exposicion:", exp_26.zona_mf.tolist())

# Calculos
m_zona["biomasa_por_centro_expuesto"] = m_zona["biomasa_ciclo_t"] / m_zona["n_centros_salmon"]
m_zona["peces_por_centro_expuesto"] = m_zona["peces_autorizados"] / m_zona["n_centros_salmon"]
# ratio centros con DS / centros expuestos (indica cuántos centros NO tienen informe DS)
m_zona["ratio_ds_over_expuesto"] = m_zona["n_centros"] / m_zona["n_centros_salmon"]
m_zona["pct_centros_sin_ds"] = (1 - m_zona["ratio_ds_over_expuesto"]) * 100

# Orden norte-sur segun AGENTS.md (se calcula desde estaciones_CTD_con_ZONA_MACROFAUNA.csv)
est = pd.read_csv(os.path.join(BASE, "estaciones_CTD_con_ZONA_MACROFAUNA.csv"))
orden_ns = est.groupby("zona_mf")["lat"].mean().sort_values(ascending=True).index.tolist()
# Asegurar que todas las zonas de m_zona esten en el orden
orden_ns = [z for z in orden_ns if z in m_zona.zona_mf.unique()]
m_zona["orden_ns"] = m_zona.zona_mf.map({z: i for i, z in enumerate(orden_ns)})
m_zona = m_zona.sort_values(["orden_ns", "zona_mf"]).drop(columns="orden_ns")

cols_show = ["zona_mf", "n_centros", "n_centros_salmon", "n_acs", "peces_autorizados",
             "biomasa_ciclo_t", "n_tend_anom_sig", "biomasa_por_centro_expuesto",
             "peces_por_centro_expuesto", "ratio_ds_over_expuesto", "pct_centros_sin_ds"]
print("\n--- Tabla cruzada zona 2026-05 ---")
print(m_zona[cols_show].round(4).to_string(index=False))
m_zona.to_csv(os.path.join(OUT, "zona_2026_05_cruzado.csv"), index=False)

# Correlaciones de Pearson (solo zonas con ambos valores no nulos)
print("\n--- Correlaciones de Pearson (zona, 2026-05) ---")
for xcol, ycol in [("biomasa_ciclo_t", "n_centros_salmon"),
                   ("biomasa_ciclo_t", "n_tend_anom_sig"),
                   ("peces_autorizados", "n_tend_anom_sig")]:
    sub = m_zona[[xcol, ycol]].dropna()
    if len(sub) >= 3:
        r, p = stats.pearsonr(sub[xcol], sub[ycol])
        print(f"r({xcol} vs {ycol}) = {r:.4f}, p = {p:.4f}, n = {len(sub)}")
    else:
        print(f"r({xcol} vs {ycol}): n insuficiente ({len(sub)})")

# Top 5 zonas por biomasa autorizada por ciclo
print("\n--- Top 5 zonas por biomasa autorizada por ciclo (2026-05) ---")
top5 = m_zona.nlargest(5, "biomasa_ciclo_t")[["zona_mf", "biomasa_ciclo_t", "peces_autorizados", "n_centros", "n_centros_salmon"]]
print(top5.round(2).to_string(index=False))

# Alta capacidad / baja exposicion y viceversa
print("\n--- Zonas con alta capacidad autorizada pero baja exposicion ---")
# alta capacidad: biomasa > mediana; baja exposicion: n_centros_salmon <= mediana
med_bio = m_zona["biomasa_ciclo_t"].median()
med_exp = m_zona["n_centros_salmon"].median()
alta_baja = m_zona[(m_zona["biomasa_ciclo_t"] > med_bio) & (m_zona["n_centros_salmon"] <= med_exp)]
baja_alta = m_zona[(m_zona["biomasa_ciclo_t"] <= med_bio) & (m_zona["n_centros_salmon"] > med_exp)]
print(f"Mediana biomasa = {med_bio:.2f} t; mediana centros expuestos = {med_exp:.1f}")
print("Alta capacidad / baja exposicion:")
print(alta_baja[["zona_mf", "biomasa_ciclo_t", "n_centros_salmon"]].round(2).to_string(index=False))
print("Baja capacidad / alta exposicion:")
print(baja_alta[["zona_mf", "biomasa_ciclo_t", "n_centros_salmon"]].round(2).to_string(index=False))

# ---------------- B. Por ACS (2026-05) ----------------
print("\n" + "=" * 90)
print("B. POR ACS - periodo 2026-05")
print("=" * 90)

ds_acs_26 = ds_acs[ds_acs.periodo == "2026-05"].copy()
prs_acs_26 = prs_acs[prs_acs.periodo == "2026-05"].copy()

m_acs = ds_acs_26.merge(prs_acs_26, on="acs", how="outer", suffixes=("_ds", "_prs"))
m_acs["ratio_ds_over_prs"] = m_acs["peces_autorizados"] / m_acs["peces_limite_acs_total"]
m_acs["dif_peces_ds_menos_prs"] = m_acs["peces_autorizados"] - m_acs["peces_limite_acs_total"]
m_acs["sobre_capacidad"] = m_acs["dif_peces_ds_menos_prs"] > 0

print("\n--- Cruzamiento DS vs PRS por ACS (2026-05) ---")
cols_acs = ["acs", "zona_mf_ref_ds", "zona_mf_ref_prs", "n_centros", "peces_autorizados",
            "biomasa_ciclo_t", "n_titulares", "peces_limite_acs_total",
            "ratio_ds_over_prs", "dif_peces_ds_menos_prs", "sobre_capacidad"]
print(m_acs[cols_acs].round(4).to_string(index=False))
m_acs.to_csv(os.path.join(OUT, "acs_2026_05_ds_prs.csv"), index=False)

print("\n--- ACS donde limite PRS < peces autorizados DS (sobre-capacidad potencial) ---")
sc = m_acs[m_acs.sobre_capacidad].sort_values("dif_peces_ds_menos_prs", ascending=False)
print(f"N de ACS con sobre-capacidad: {len(sc)}")
print(sc[["acs", "zona_mf_ref_ds", "peces_autorizados", "peces_limite_acs_total",
          "ratio_ds_over_prs", "dif_peces_ds_menos_prs"]].round(2).to_string(index=False))

# Totales ACS
tot_ds = ds_acs_26.peces_autorizados.sum()
tot_prs = prs_acs_26.peces_limite_acs_total.sum()
print(f"\nTotal peces autorizados DS (ACS 2026-05): {tot_ds:,}")
print(f"Total peces limite PRS (ACS 2026-05): {tot_prs:,}")
print(f"Ratio global DS/PRS = {tot_ds/tot_prs:.4f}")

# ---------------- C. Por titular (2026-05) ----------------
print("\n" + "=" * 90)
print("C. POR TITULAR/EMPRESA - periodo 2026-05")
print("=" * 90)

ds_tit_26 = ds_tit[ds_tit.periodo == "2026-05"].copy().sort_values("biomasa_ciclo_t", ascending=False)
print("\n--- Top 10 titulares por biomasa autorizada por ciclo (2026-05) ---")
top10 = ds_tit_26.head(10)
print(top10.round(2).to_string(index=False))

total_bio = ds_tit_26.biomasa_ciclo_t.sum()
total_peces = ds_tit_26.peces_autorizados.sum()
top3_bio = ds_tit_26.head(3).biomasa_ciclo_t.sum()
top5_bio = ds_tit_26.head(5).biomasa_ciclo_t.sum()
print(f"\nBiomasa total (titulares, 2026-05): {total_bio:,.2f} t")
print(f"Peces totales (titulares, 2026-05): {total_peces:,}")
print(f"Top 3 titulares: {top3_bio:,.2f} t = {top3_bio/total_bio*100:.2f}% del total")
print(f"Top 5 titulares: {top5_bio:,.2f} t = {top5_bio/total_bio*100:.2f}% del total")
print(f"N titulares: {len(ds_tit_26)}")
ds_tit_26.to_csv(os.path.join(OUT, "titular_2026_05_ranking.csv"), index=False)

# ---------------- D. Cambio entre periodos ----------------
print("\n" + "=" * 90)
print("D. CAMBIO ENTRE PERIODOS (2025-11 vs 2026-05)")
print("=" * 90)

ds_25 = ds_zona[ds_zona.periodo == "2025-11"].copy()
m_cambio = ds_25[["zona_mf", "peces_autorizados", "biomasa_ciclo_t"]].merge(
    ds_26[["zona_mf", "peces_autorizados", "biomasa_ciclo_t"]],
    on="zona_mf", how="inner", suffixes=("_25", "_26"))
m_cambio["var_peces_pct"] = (m_cambio["peces_autorizados_26"] - m_cambio["peces_autorizados_25"]) / m_cambio["peces_autorizados_25"] * 100
m_cambio["var_biomasa_pct"] = (m_cambio["biomasa_ciclo_t_26"] - m_cambio["biomasa_ciclo_t_25"]) / m_cambio["biomasa_ciclo_t_25"] * 100

print("\n--- Variacion % por zona (zonas presentes en ambos periodos) ---")
print(m_cambio[["zona_mf", "peces_autorizados_25", "peces_autorizados_26", "var_peces_pct",
                "biomasa_ciclo_t_25", "biomasa_ciclo_t_26", "var_biomasa_pct"]].round(2).to_string(index=False))
m_cambio.to_csv(os.path.join(OUT, "cambio_periodos_por_zona.csv"), index=False)

# PRS total cambio
prs_25 = prs_res[prs_res.periodo == "2025-11"].iloc[0]
prs_26 = prs_res[prs_res.periodo == "2026-05"].iloc[0]
print(f"\nPRS peces max a sembrar total 2025-11: {prs_25.peces_max_sembrar_total:,}")
print(f"PRS peces max a sembrar total 2026-05: {prs_26.peces_max_sembrar_total:,}")
print(f"Variacion % PRS total: {(prs_26.peces_max_sembrar_total - prs_25.peces_max_sembrar_total)/prs_25.peces_max_sembrar_total*100:.2f}%")

# ---------------- Resumen ejecutivo de numeros clave ----------------
print("\n" + "=" * 90)
print("RESUMEN DE CIFRAS CLAVE (2026-05)")
print("=" * 90)
print(f"Zonas con DS reportadas: {len(ds_26)}")
print(f"Peces autorizados totales DS (zona, 2026-05): {ds_26.peces_autorizados.sum():,}")
print(f"Biomasa total DS (zona, 2026-05): {ds_26.biomasa_ciclo_t.sum():,.2f} t")
print(f"Centros con DS (zona, 2026-05): {ds_26.n_centros.sum()}")
print(f"Centros expuestos totales (exposicion, 2026-05): {exp_26.n_centros_salmon.sum()}")
print(f"Ratio centros con DS / centros expuestos (global): {ds_26.n_centros.sum()/exp_26.n_centros_salmon.sum():.4f}")
print(f"Centro expuestos SIN informe DS: {len(cov)}")

print("\nScript finalizado. Salidas en:", OUT)
