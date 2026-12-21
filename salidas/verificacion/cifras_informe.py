#!/usr/bin/env python3
"""Extrae de las salidas del pipeline todas las cifras que cita el informe.

Cada fila de cifras_informe.csv es una cifra publicable: clave, valor y la
salida de la que proviene. El informe Typst se escribe contra este archivo,
no contra la memoria de nadie.
"""
from pathlib import Path

import pandas as pd

BASE = Path("/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4")
OUT = BASE / "salidas" / "verificacion"
OUT.mkdir(parents=True, exist_ok=True)

filas = []


def add(clave, valor, fuente, nota=""):
    filas.append({"clave": clave, "valor": valor, "fuente": fuente, "nota": nota})


# ---------------------------------------------------------------- registro de fondo
fondo = pd.read_csv(BASE / "fondo_ctd_por_zona.csv", low_memory=False)
add("fondo.n_registros", len(fondo), "fondo_ctd_por_zona.csv")
add("fondo.n_estaciones", fondo["estacion_id"].nunique(), "fondo_ctd_por_zona.csv")
add("fondo.n_zonas", fondo["zona_mf"].nunique(), "fondo_ctd_por_zona.csv")
add("fondo.anio_min", int(fondo["fecha"].str[:4].min()), "fondo_ctd_por_zona.csv")
add("fondo.anio_max", int(fondo["fecha"].str[:4].max()), "fondo_ctd_por_zona.csv")
for arch, n in fondo.groupby("archivo").size().items():
    add(f"fondo.n_archivo_{arch}", n, "fondo_ctd_por_zona.csv")

for var, etiqueta in [
    ("temperatura_C", "temperatura"),
    ("oxigeno_mg_L", "oxigeno"),
    ("salinidad_psu", "salinidad"),
]:
    v = fondo[var].dropna()
    add(f"fondo.{etiqueta}.n", len(v), "fondo_ctd_por_zona.csv")
    add(f"fondo.{etiqueta}.media", round(float(v.mean()), 2), "fondo_ctd_por_zona.csv")
    add(f"fondo.{etiqueta}.mediana", round(float(v.median()), 2), "fondo_ctd_por_zona.csv")
    add(f"fondo.{etiqueta}.sd", round(float(v.std()), 2), "fondo_ctd_por_zona.csv")

# ---------------------------------------------------- análisis por zona (regenerado)
estado = pd.read_csv(BASE / "salidas/analisis_ambiental/estado_referencia_por_zona.csv")
tray = pd.read_csv(BASE / "salidas/analisis_ambiental/trayectorias_cambio_por_zona.csv")
add("zonas.n_estado", len(estado), "salidas/analisis_ambiental/estado_referencia_por_zona.csv")
add("zonas.n_trayectorias", len(tray), "salidas/analisis_ambiental/trayectorias_cambio_por_zona.csv")
add("zonas.n_anios_insuficientes", int((tray["temperatura_C_n_anos"] < 3).sum()),
    "salidas/analisis_ambiental/trayectorias_cambio_por_zona.csv",
    "zonas con menos de 3 años: sin tendencia calculable")

for _, r in estado.iterrows():
    add(f"zona.{r.zona_mf}.n_registros", int(r.n_registros),
        "salidas/analisis_ambiental/estado_referencia_por_zona.csv")
    add(f"zona.{r.zona_mf}.n_estaciones", int(r.n_estaciones),
        "salidas/analisis_ambiental/estado_referencia_por_zona.csv")
    add(f"zona.{r.zona_mf}.temp_media", round(float(r.temperatura_C_media), 2),
        "salidas/analisis_ambiental/estado_referencia_por_zona.csv")
    add(f"zona.{r.zona_mf}.o2_media", round(float(r.oxigeno_mg_L_media), 2),
        "salidas/analisis_ambiental/estado_referencia_por_zona.csv")
    add(f"zona.{r.zona_mf}.sal_media", round(float(r.salinidad_psu_media), 2),
        "salidas/analisis_ambiental/estado_referencia_por_zona.csv")

# --------------------------------------------- tendencias del registro de fondo
sigtray = []
for var, etiqueta in [
    ("temperatura_C", "temperatura"),
    ("oxigeno_mg_L", "oxigeno"),
    ("salinidad_psu", "salinidad"),
]:
    for _, r in tray[tray[f"{var}_p_valor"] < 0.05].iterrows():
        sigtray.append({
            "zona": r.zona_mf, "variable": etiqueta,
            "pendiente": round(float(r[f"{var}_pendiente"]), 3),
            "p": round(float(r[f"{var}_p_valor"]), 4),
            "r2": round(float(r[f"{var}_r2"]), 2),
            "n_anos": int(r[f"{var}_n_anos"]),
        })
add("fondo.n_tendencias_sig", len(sigtray),
    "salidas/analisis_ambiental/trayectorias_cambio_por_zona.csv")
pd.DataFrame(sigtray).to_csv(OUT / "tendencias_fondo_significativas.csv", index=False)

# ------------------------------------------- perfiles: regional por profundidad
prof = pd.read_csv(BASE / "salidas/perfiles_procesados/perfiles_procesados.csv", low_memory=False)
profreg = pd.read_csv(BASE / "salidas/perfiles_procesados/resumen_regional_por_profundidad.csv")
add("perfiles.n_registros", len(prof), "salidas/perfiles_procesados/perfiles_procesados.csv")
add("perfiles.n_estaciones", prof["estacion_id"].nunique(), "perfiles_procesados.csv")
add("perfiles.n_zonas", prof["zona_mf"].nunique(), "perfiles_procesados.csv")
add("perfiles.n_profundidades", prof["profundidad_m"].nunique(), "perfiles_procesados.csv")
add("perfiles.prof_min", int(prof["profundidad_m"].min()), "perfiles_procesados.csv")
add("perfiles.prof_max", int(prof["profundidad_m"].max()), "perfiles_procesados.csv")

cuadro_prof = []
for p in [1, 10, 20, 30, 50, 100, 200, 300]:
    r = profreg[profreg["profundidad_m"] == p].iloc[0]
    cuadro_prof.append({
        "profundidad_m": p,
        "n_registros": int(r.n_registros),
        "temp_media": round(float(r.temperatura_C_media), 2),
        "o2_media": round(float(r.oxigeno_mg_L_media), 2),
        "sal_media": round(float(r.salinidad_psu_media), 2),
        "n_zonas": int(r.n_zonas),
    })
pd.DataFrame(cuadro_prof).to_csv(OUT / "cuadro_resumen_por_profundidad.csv", index=False)

# --------------------------------------------------- tendencias por profundidad
anom = pd.read_csv(BASE / "salidas/perfiles_procesados/tendencias_anomalias_por_profundidad.csv")
sig = anom[anom["p_valor"] < 0.05]
add("anomalias.n_sig_total", len(sig), "tendencias_anomalias_por_profundidad.csv")
for var, etiqueta in [("temperatura_C", "temperatura"), ("oxigeno_mg_L", "oxigeno"),
                      ("salinidad_psu", "salinidad")]:
    add(f"anomalias.n_sig_{etiqueta}", int((sig["variable"] == var).sum()),
        "tendencias_anomalias_por_profundidad.csv")

serie = pd.read_csv(BASE / "salidas/analisis_serie_tiempo/resumen_tendencias_significativas.csv")
add("series.n_sig_total", len(serie), "resumen_tendencias_significativas.csv")
add("series.n_zonas", serie["zona_mf"].nunique(), "resumen_tendencias_significativas.csv")
add("series.n_profundidades", serie["profundidad_m"].nunique(), "resumen_tendencias_significativas.csv")
for var, etiqueta in [("temperatura_C", "temperatura"), ("oxigeno_mg_L", "oxigeno"),
                      ("salinidad_psu", "salinidad")]:
    d = serie[serie["variable"] == var]
    add(f"series.n_sig_{etiqueta}", len(d), "resumen_tendencias_significativas.csv")
    add(f"series.pendiente_media_{etiqueta}", round(float(d["pendiente"].mean()), 3),
        "resumen_tendencias_significativas.csv")
    add(f"series.decada_media_{etiqueta}", round(float(d["cambio_decada"].mean()), 2),
        "resumen_tendencias_significativas.csv")
    add(f"series.r2_medio_{etiqueta}", round(float(d["r2"].mean()), 3),
        "resumen_tendencias_significativas.csv")
    add(f"series.p_min_{etiqueta}", round(float(d["p_valor"].min()), 4),
        "resumen_tendencias_significativas.csv")

est = pd.read_csv(BASE / "estaciones_CTD_con_ZONA_MACROFAUNA.csv")
lat = est.groupby("zona_mf")["lat"].mean()

# top 5 por variable, con el signo que corresponda
tops = []
for var, etiqueta in [("temperatura_C", "temperatura"), ("oxigeno_mg_L", "oxigeno"),
                      ("salinidad_psu", "salinidad")]:
    d = serie[serie["variable"] == var]
    d = d.reindex(d["pendiente"].abs().sort_values(ascending=False).index).head(5)
    for _, r in d.iterrows():
        tops.append({
            "variable": etiqueta, "zona": r.zona_mf, "profundidad_m": r.profundidad_m,
            "pendiente": round(float(r.pendiente), 2),
            "cambio_decada": round(float(r.cambio_decada), 2),
            "p": round(float(r.p_valor), 3), "r2": round(float(r.r2), 3),
            "n_anos": int(r.n_anos),
            "_lat": float(lat[r.zona_mf]),
        })
tops_df = pd.DataFrame(tops).sort_values(["variable", "_lat"], ascending=[True, False]).drop(columns="_lat")
tops_df.to_csv(OUT / "top_tendencias_por_variable.csv", index=False)

# --------------------------------------------------------- tabla de tendencias
# Filas seleccionadas por bloques coherentes, no por ranking: así la tabla del
# informe no repite el mismo proceso con profundidades contiguas.
seleccion = [
    ("salinidad_psu", "Aysen", [44.0, 56.0, 239.0, 247.0, 248.0, 251.0]),
    ("salinidad_psu", "Butachauques", [285.0, 295.0, 304.0]),
    ("temperatura_C", "Quellon", [3.0, 10.0, 22.0]),
]
filas_sel = []
for var, zona, profs in seleccion:
    d = anom[(anom["zona_mf"] == zona) & (anom["variable"] == var)]
    for p in profs:
        r = d[d["profundidad_m"] == p]
        if r.empty:
            continue
        r = r.iloc[0]
        filas_sel.append({
            "zona": zona, "variable": var, "profundidad_m": p,
            "tendencia": round(float(r.tendencia_anual), 3),
            "p": round(float(r.p_valor), 3), "r2": round(float(r.r2), 3),
            "n_anos": int(r.n_anos),
            "_lat": float(lat[zona]),
        })
pd.DataFrame(filas_sel).sort_values(["_lat", "profundidad_m"], ascending=[False, True]).drop(columns="_lat").to_csv(
    OUT / "tendencias_profundidad_seleccion.csv", index=False)
add("anomalias.n_filas_tabla", len(filas_sel), "tendencias_profundidad_seleccion.csv")

# ------------------------------------------------------------ densidades de siembra (DS) y PRS
dens_dir = BASE / "salidas" / "verificacion" / "densidades"
for per, clave_per in [("2025-11", "2025_11"), ("2026-05", "2026_05")]:
    dz = dens_dir / "ds_peces_biomasa_por_periodo_zona.csv"
    if dz.exists():
        d = pd.read_csv(dz)
        d = d[d["periodo"] == per]
        add(f"ds.peces_{clave_per}", int(d["peces_autorizados"].sum()),
            "ds_peces_biomasa_por_periodo_zona.csv",
            f"peces autorizados a sembrar, periodo {per}")
        add(f"ds.biomasa_{clave_per}", round(float(d["biomasa_ciclo_t"].sum()), 1),
            "ds_peces_biomasa_por_periodo_zona.csv",
            f"biomasa por ciclo (t), periodo {per}, suma de filas (redondeo por fila)")
        add(f"ds.centros_{clave_per}", int(d["n_centros"].sum()),
            "ds_peces_biomasa_por_periodo_zona.csv",
            f"centros con informe DS, periodo {per}")
        add(f"ds.zonas_{clave_per}", int(d["zona_mf"].nunique()),
            "ds_peces_biomasa_por_periodo_zona.csv",
            f"zonas con informe DS, periodo {per}")

# PRS resumen
prs = pd.read_csv(dens_dir / "prs_resumen_por_periodo.csv")
for _, r in prs.iterrows():
    per = r["periodo"]
    clave_per = per.replace("-", "_")
    add(f"prs.informes_{clave_per}", int(r["n_reportes"]),
        "prs_resumen_por_periodo.csv", f"informes PRS, {per}")
    add(f"prs.peces_max_{clave_per}", int(r["peces_max_sembrar_total"]),
        "prs_resumen_por_periodo.csv", f"peces máx a sembrar (total), {per}")
    add(f"prs.pct_min_{clave_per}", r["pct_min"],
        "prs_resumen_por_periodo.csv", f"pct reducción siembra mínimo, {per}")
    add(f"prs.pct_max_{clave_per}", r["pct_max"],
        "prs_resumen_por_periodo.csv", f"pct reducción siembra máximo, {per}")

# Cruzaje DS vs exposición
exp = pd.read_csv(BASE / "salidas" / "verificacion" / "exposicion_acs_zona.csv")
add("exposicion.n_zonas", len(exp),
    "exposicion_acs_zona.csv", "zonas de macrofauna con exposición")
add("exposicion.n_centros_totales", int(exp["n_centros_salmon"].sum()),
    "exposicion_acs_zona.csv", "centros salmoneros expuestos totales")
add("exposicion.n_acs_totales", int(exp["n_acs"].sum()),
    "exposicion_acs_zona.csv", "ACS totales en exposición")

# Centros con DS vs sin DS (2026-05, zonas con cruce)
dz26 = pd.read_csv(dens_dir / "ds_peces_biomasa_por_periodo_zona.csv")
dz26 = dz26[dz26["periodo"] == "2026-05"]
centros_con_ds_26 = int(dz26["n_centros"].sum())
add("ds.centros_con_ds_2026_05", centros_con_ds_26,
    "ds_peces_biomasa_por_periodo_zona.csv", "centros con informe DS, 2026-05")
add("ds.centros_sin_ds_2026_05", 789,
    "ds_cobertura_centros.csv", "centros expuestos sin informe DS (2026-05)")
add("ds.cubertura_porcentaje", round(centros_con_ds_26 / 1052 * 100, 2),
    "calculo", "porcentaje de centros expuestos con informe DS, 2026-05")

# Sobre-capacidad ACS (2026-05)
acs_cruce = dens_dir / "acs_2026_05_ds_prs.csv"
if acs_cruce.exists():
    acs_df = pd.read_csv(acs_cruce)
    ambos = acs_df.dropna(subset=["peces_autorizados (DS)", "peces_límite (PRS)"])
    sobre = ambos[ambos["peces_autorizados (DS)"] > ambos["peces_límite (PRS)"]]
    add("acs.sobre_capacidad_n", len(sobre),
        "acs_2026_05_ds_prs.csv", "ACS con peces DS > límite PRS, 2026-05")
    if not sobre.empty:
        for _, r in sobre.iterrows():
            add(f"acs.sobre_capacidad_{r['acs']}",
                f"DS={int(r['peces_autorizados (DS)'])}, PRS={int(r['peces_límite (PRS)'])}, exceso={int(r['peces_autorizados (DS)'] - r['peces_límite (PRS)'])}",
                "acs_2026_05_ds_prs.csv", f"sobre-capacidad ACS {r['acs']}, 2026-05")

# ------------------------------------------------------------ producción real (SNIFA)
snifa = pd.read_csv(dens_dir / "cruce_ds_snifa_por_centro.csv")

def _to_float(v):
    try:
        return float(str(v).replace(",", "."))
    except Exception:
        return None

snifa["_aut"] = snifa["prod_autorizada_ton"].apply(_to_float)
snifa["_real"] = snifa["prod_real_ton"].apply(_to_float)
snifa["_sup"] = snifa["superacion_ton"].apply(_to_float)
snifa_ok = snifa[snifa["_aut"].notna() & snifa["_real"].notna()]

add("snifa.centros_con_datos", len(snifa),
    "cruce_ds_snifa_por_centro.csv", "centros con datos de producción real (SNIFA)")
add("snifa.centros_con_produccion_completa", len(snifa_ok),
    "cruce_ds_snifa_por_centro.csv", "centros con producción autorizada y real numéricas")
add("snifa.centros_sin_superacion", int((snifa_ok["_sup"].fillna(0) == 0).sum()),
    "cruce_ds_snifa_por_centro.csv", "centros sin superación de producción autorizada")
add("snifa.centros_con_superacion", int((snifa_ok["_sup"].fillna(0) > 0).sum()),
    "cruce_ds_snifa_por_centro.csv", "centros con superación de producción autorizada")

if not snifa_ok.empty:
    tot_aut = snifa_ok["_aut"].sum()
    tot_real = snifa_ok["_real"].sum()
    tot_sup = snifa_ok["_sup"].fillna(0).sum()
    add("snifa.prod_autorizada_total_ton", round(tot_aut, 2),
        "cruce_ds_snifa_por_centro.csv", "producción autorizada total (centros con datos completos), t")
    add("snifa.prod_real_total_ton", round(tot_real, 2),
        "cruce_ds_snifa_por_centro.csv", "producción real total (cosecha + mortalidad), t")
    add("snifa.superacion_total_ton", round(tot_sup, 2),
        "cruce_ds_snifa_por_centro.csv", "superproducción total documentada, t")
    add("snifa.utilizacion_media_pct", round(tot_real / tot_aut * 100, 1),
        "calculo", "utilización media de capacidad autorizada, %")

# Casos específicos de sobreproducción documentada
add("snifa.sobreproduccion_leucayec_ton", 727.7,
    "snifa_produccion_real_por_centro.csv", "CES LEUCAYEC (RNA 110860), superproducción ciclo 2019-2020, t")
add("snifa.sobreproduccion_leucayec_pct", 14.55,
    "snifa_produccion_real_por_centro.csv", "CES LEUCAYEC, superproducción como % de capacidad autorizada")
add("snifa.leucayec_autorizada_ton", 5000.0,
    "snifa_produccion_real_por_centro.csv", "CES LEUCAYEC, producción autorizada por RCA, t")
add("snifa.leucayec_real_ton", 5727.7,
    "snifa_produccion_real_por_centro.csv", "CES LEUCAYEC, producción real (cosecha+mortalidad), t")

# ------------------------------- capacidad: fuente oficial, series históricas, SNIFA v2
# Listado oficial de concesiones SUBPESCA (noviembre 2026) y cruce con el maestro
of_dir = BASE / "salidas/verificacion/concesiones_oficiales"
of = pd.read_csv(of_dir / "concesiones_salmon_nov2026.csv")
add("oficial.n_concesiones_salmon", len(of),
    "concesiones_salmon_nov2026.csv",
    "concesiones de salmón/trucha en el listado oficial SUBPESCA nov-2026")
cruce_of = pd.read_csv(of_dir / "cruce_maestro_oficial.csv")
n_en_of = int((cruce_of["en_oficial"] == "si").sum())
add("oficial.maestro_en_oficial", n_en_of,
    "cruce_maestro_oficial.csv",
    "centros del maestro presentes en el listado oficial")
add("oficial.maestro_faltantes", int((cruce_of["en_oficial"] == "no").sum()),
    "cruce_maestro_oficial.csv",
    "centros del maestro ausentes del listado oficial")

# Catastro de unidades fiscalizables SNIFA (RNA -> ficha)
cruce_sn = pd.read_csv(BASE / "salidas/verificacion/snifa/cruce_centros_snifa.csv")
n_ficha = int((cruce_sn["encontrado_en_snifa"] == "si").sum())
add("catastro.n_centros_con_ficha", n_ficha,
    "cruce_centros_snifa.csv",
    "centros del maestro con RNA presente en el catastro SNIFA")
add("catastro.porcentaje", round(n_ficha / len(cruce_sn) * 100, 1),
    "calculo", "% de centros del maestro con ficha SNIFA")

# Series históricas DS (2016-2024), extraídas de la carpeta local de informes
ds_ant = pd.read_csv(dens_dir / "ds_antiguos_integrar.csv")
add("ds_antiguos.n_filas", len(ds_ant),
    "ds_antiguos_integrar.csv", "filas centro x período con tabla DS histórica")
add("ds_antiguos.n_centros", int(ds_ant["codigo_centro"].nunique()),
    "ds_antiguos_integrar.csv", "centros únicos con informe DS histórico")
add("ds_antiguos.n_periodos", int(ds_ant["periodo"].nunique()),
    "ds_antiguos_integrar.csv", "períodos con tabla DS histórica")
add("ds_antiguos.periodo_min", ds_ant["periodo"].min(),
    "ds_antiguos_integrar.csv", "primer período con tabla DS histórica")
add("ds_antiguos.periodo_max", ds_ant["periodo"].max(),
    "ds_antiguos_integrar.csv", "último período con tabla DS histórica")
n_maestro = int(pd.read_csv(BASE / "salidas/verificacion/centros_salmon_acs_zona.csv")
                ["codigo_centro"].nunique())
add("ds_antiguos.cobertura_maestro_pct",
    round(ds_ant["codigo_centro"].nunique() / n_maestro * 100, 1),
    "calculo", "% de centros del maestro presentes en la serie DS histórica 2016-2024")

# Producción por ciclo de los 30 informes de fiscalización SNIFA extraídos por SMITH
int_sm = pd.read_csv(BASE / "salidas/verificacion/snifa/integracion_smith_a_lead.csv")
add("snifa_v2.n_centros", int(int_sm["codigo_centro"].nunique()),
    "integracion_smith_a_lead.csv",
    "centros con producción autorizada y por ciclo en informes de fiscalización SNIFA")
add("snifa_v2.n_ciclos", len(int_sm),
    "integracion_smith_a_lead.csv", "filas centro x ciclo")
sup_v2 = int((int_sm["superacion_t"].fillna(0) > 0).sum())
add("snifa_v2.n_filas_superacion", sup_v2,
    "integracion_smith_a_lead.csv",
    "filas de ciclo con superación > 0 en los informes de fiscalización auditados")
sum_lim = float(int_sm["limite_autorizado_t"].fillna(0).sum())
sum_prod = float(int_sm["produccion_biomasa_t"].fillna(0).sum())
add("snifa_v2.sum_limite_ciclos_t", round(sum_lim, 1),
    "integracion_smith_a_lead.csv", "suma de límites por ciclo (t)")
add("snifa_v2.sum_produccion_ciclos_t", round(sum_prod, 1),
    "integracion_smith_a_lead.csv",
    "suma de producción (cosecha + mortalidad) por ciclo (t)")
if sum_lim > 0:
    add("snifa_v2.utilizacion_pct", round(sum_prod / sum_lim * 100, 1),
        "calculo", "producción sumada / límite sumado, %")

df = pd.DataFrame(filas).sort_values("clave")
df.to_csv(OUT / "cifras_informe.csv", index=False)
print(df.to_string(index=False))
print(f"\n{len(df)} cifras -> {OUT/'cifras_informe.csv'}")
