#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera el reporte final integrado: producción real (SNIFA) vs producción máxima
autorizada (densidades de siembra IFOP + límites PRS) por centro salmonero.

Lee:
- salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv
- salidas/verificacion/densidades/prs_limites_por_acs.csv
- salidas/verificacion/densidades/prs_resumen_por_periodo.csv
- salidas/verificacion/densidades/ds_peces_biomasa_por_periodo_zona.csv
- salidas/verificacion/densidades/ds_peces_biomasa_por_periodo_acs.csv

Escribe:
- salidas/verificacion/snifa/REPORTE_FINAL_real_vs_autorizado.md
- salidas/verificacion/snifa/resumen_cifras_clave.csv
"""
import csv
import os
from collections import defaultdict

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
OUT = os.path.join(BASE, "salidas/verificacion/snifa")
os.makedirs(OUT, exist_ok=True)


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(s):
    if s is None or str(s).strip() == "":
        return None
    s = str(s).strip()
    try:
        if "," in s:
            return float(s.replace(".", "").replace(",", "."))
        elif "." in s:
            partes = s.split(".")
            if len(partes[-1]) == 3:
                return float(s.replace(".", ""))
            else:
                return float(s)
        else:
            return float(s)
    except Exception:
        return None


# ============================================================
# 1. Cruce maestro
# ============================================================
maestro_path = os.path.join(OUT, "cruce_maestro_real_vs_autorizado.csv")
maestro = read_csv(maestro_path)
print(f"Cruce maestro: {len(maestro)} filas")

con_real = [r for r in maestro if r["tiene_produccion_real"] == "si"]
sin_real = [r for r in maestro if r["tiene_produccion_real"] == "no"]
print(f"  Con produccion real: {len(con_real)}")
print(f"  Sin produccion real: {len(sin_real)}")

# ============================================================
# 2. Limites PRS por ACS y periodo
# ============================================================
prs_path = os.path.join(BASE, "salidas/verificacion/densidades/prs_limites_por_acs.csv")
prs_rows = read_csv(prs_path)
prs_by_acs_per = {}
for r in prs_rows:
    per = r["periodo"].strip()
    acs = r["acs"].strip()
    peces = num(r.get("peces_limite_acs", ""))
    if acs and per:
        prs_by_acs_per[(acs, per)] = peces

print(f"\nRegistros PRS (ACS x periodo): {len(prs_by_acs_per)}")

# ============================================================
# 3. Capacidad DS por zona y periodo (resumen ya agregado)
# ============================================================
ds_zona_path = os.path.join(BASE, "salidas/verificacion/densidades/ds_peces_biomasa_por_periodo_zona.csv")
ds_zona = read_csv(ds_zona_path)

ds_acs_path = os.path.join(BASE, "salidas/verificacion/densidades/ds_peces_biomasa_por_periodo_acs.csv")
ds_acs = read_csv(ds_acs_path)

# ============================================================
# 4. Analisis por zona (solo centros con produccion real)
# ============================================================
def analisis_por_campo(campo_nombre, valor_func):
    """Agrega por zona/acs/titular usando solo centros con produccion real."""
    agg = defaultdict(lambda: {
        "n_centros_total": 0, "n_centros_unicos": set(),
        "n_con_real": 0, "biomasa_aut_total": 0.0,
        "prod_real_total": 0.0, "prod_autorizada_rca_total": 0.0,
        "diferencia_total": 0.0, "superacion_total": 0.0,
        "n_sobreproduccion": 0,
    })
    for r in maestro:
        v = valor_func(r)
        if v is None or v == "":
            v = "Sin " + campo_nombre
        a = agg[v]
        a["n_centros_total"] += 1
        a["n_centros_unicos"].add(r["codigo_centro"])
        if r["tiene_produccion_real"] == "si":
            a["n_con_real"] += 1
        try:
            a["biomasa_aut_total"] += float(r["biomasa_teorica_autorizada_t"])
        except Exception:
            pass
        try:
            a["prod_real_total"] += float(r["produccion_real_t"])
        except Exception:
            pass
        try:
            a["prod_autorizada_rca_total"] += float(r["produccion_autorizada_rca_t"])
        except Exception:
            pass
        try:
            d = float(r["diferencia_t"])
            a["diferencia_total"] += d
        except Exception:
            pass
        try:
            s = float(r["superacion_ton"])
            if s > 0:
                a["superacion_total"] += s
        except Exception:
            pass
        try:
            if r["diferencia_t"] != "" and float(r["diferencia_t"]) < 0:
                a["n_sobreproduccion"] += 1
        except Exception:
            pass
    return agg

# Por zona
por_zona = analisis_por_campo("zona", lambda r: r["zona_mf"])

# ============================================================
# 5. Cifras clave globales
# ============================================================
total_biomasa_aut = sum(float(r["biomasa_teorica_autorizada_t"]) for r in maestro
                        if r["biomasa_teorica_autorizada_t"] not in ("", None))
total_prod_real = sum(float(r["produccion_real_t"]) for r in con_real)
total_prod_aut_rca = sum(float(r["produccion_autorizada_rca_t"]) for r in con_real
                         if r["produccion_autorizada_rca_t"] not in ("", None))
total_diferencia = sum(float(r["diferencia_t"]) for r in con_real if r["diferencia_t"] not in ("", None))
total_superacion = sum(float(r["superacion_ton"]) for r in con_real
                       if r["superacion_ton"] not in ("", None) and float(r["superacion_ton"]) > 0)
n_sobre = sum(1 for r in con_real if r["diferencia_t"] not in ("", None) and float(r["diferencia_t"]) < 0)
util_global = (total_prod_real / total_biomasa_aut * 100) if total_biomasa_aut else 0
util_rca = (total_prod_real / total_prod_aut_rca * 100) if total_prod_aut_rca else 0

n_centros_totales = len(set(r["codigo_centro"] for r in maestro))
n_centros_con_real = len(set(r["codigo_centro"] for r in con_real))

# ============================================================
# 6. Escribir reporte markdown
# ============================================================
lineas = []
lineas.append("# Reporte Final: Produccion Real (SNIFA) vs Produccion Maxima Autorizada (DS + PRS)")
lineas.append("")
lineas.append("**Proyecto:** IFOP Seguimiento CTD / objetivo_4")
lineas.append("**Fecha:** 2026-12-20")
lineas.append("**Fuentes:** Densidades de siembra IFOP (DS), SNIFA Informes de Fiscalizacion Ambiental, Limites PRS")
lineas.append("")

lineas.append("## 1. Alcance y cobertura")
lineas.append("")
lineas.append(f"- Centros salmoneros en tabla base: **{len(read_csv(os.path.join(BASE, 'salidas/verificacion/centros_salmon_acs_zona.csv')))}**")
lineas.append(f"- Centros con datos de densidad de siembra (capacidad autorizada): **{n_centros_totales}**")
lineas.append(f"- Registros centro x periodo con DS: **{len(maestro)}** (2025-11: 226, 2026-05: 280)")
lineas.append(f"- Centros con produccion real extraida de SNIFA: **{n_centros_con_real}**")
lineas.append(f"- Periodos cubiertos por DS: 2025-11, 2026-05")
lineas.append("")

lineas.append("## 2. Capacidad maxima autorizada (DS - Densidades de Siembra IFOP)")
lineas.append("")
lineas.append(f"- Biomasa teorica total autorizada (todos los centros con DS): **{total_biomasa_aut:,.2f} t**")
lineas.append("")
lineas.append("### Por zona (biomasa autorizada, todos los centros con DS)")
lineas.append("")
lineas.append("| zona_mf | n_centros_DS | biomasa_autorizada_t | peces_autorizados |")
lineas.append("|---|---|---:|---:|")
ds_por_zona = defaultdict(lambda: {"n": 0, "biomasa": 0.0, "peces": 0})
for r in maestro:
    z = r["zona_mf"] or "Sin zona"
    ds_por_zona[z]["n"] += 1
    try: ds_por_zona[z]["biomasa"] += float(r["biomasa_teorica_autorizada_t"])
    except: pass
    try: ds_por_zona[z]["peces"] += float(r["peces_autorizados"]) if r["peces_autorizados"] not in ("", None) else 0
    except: pass
for z in sorted(ds_por_zona.keys(), key=lambda x: -ds_por_zona[x]["biomasa"]):
    d = ds_por_zona[z]
    lineas.append(f"| {z} | {d['n']} | {d['biomasa']:,.2f} | {d['peces']:,.0f} |")
lineas.append("")

lineas.append("## 3. Produccion real (SNIFA - Informes de Fiscalizacion Ambiental)")
lineas.append("")
lineas.append(f"- Produccion real total (centros con dato SNIFA): **{total_prod_real:,.2f} t**")
lineas.append(f"- Produccion autorizada RCA (centros con dato SNIFA): **{total_prod_aut_rca:,.2f} t**")
lineas.append(f"- Diferencia (DS biomasa autorizada - produccion real): **{total_diferencia:,.2f} t**")
lineas.append(f"- Utilizacion de capacidad autorizada (DS): **{util_global:.1f} %**")
lineas.append(f"- Utilizacion de capacidad autorizada (RCA): **{util_rca:.1f} %**")
lineas.append(f"- Superproduccion total documentada: **{total_superacion:,.2f} t**")
lineas.append(f"- Centros con superproduccion (produccion real > capacidad DS): **{n_sobre}**")
lineas.append("")

lineas.append("### Detalle de centros con produccion real (SNIFA)")
lineas.append("")
lineas.append("| codigo_centro | centro | zona_mf | ACS | periodo DS | biomasa_DS_t | produccion_real_t | diferencia_t | utilizacion_% | superacion_t |")
lineas.append("|---|---|---|---|---|---:|---:|---:|---:|---:|")
for r in sorted(con_real, key=lambda x: -float(x["produccion_real_t"]) if x["produccion_real_t"] not in ("", None) else 0):
    lineas.append(f"| {r['codigo_centro']} | {r['nombre_centro'][:40]} | {r['zona_mf'] or '-'} | {r['acs'] or '-'} | {r['periodo_ds']} | {r['biomasa_teorica_autorizada_t']} | {r['produccion_real_t']} | {r['diferencia_t']} | {r['utilizacion_capacidad_pct']} | {r['superacion_ton']} |")
lineas.append("")

lineas.append("## 4. Analisis por zona (centros con produccion real SNIFA)")
lineas.append("")
lineas.append("| zona_mf | centros_con_real | biomasa_DS_t | produccion_real_t | diferencia_t | utilizacion_% | centros_sobreproduccion |")
lineas.append("|---|---:|---:|---:|---:|---:|---:|")
for z in sorted(por_zona.keys(), key=lambda x: -por_zona[x]["prod_real_total"]):
    a = por_zona[z]
    if a["n_con_real"] == 0:
        continue
    util = (a["prod_real_total"] / a["biomasa_aut_total"] * 100) if a["biomasa_aut_total"] else 0
    lineas.append(f"| {z} | {a['n_con_real']} | {a['biomasa_aut_total']:,.2f} | {a['prod_real_total']:,.2f} | {a['diferencia_total']:,.2f} | {util:.1f}% | {a['n_sobreproduccion']} |")
lineas.append("")

lineas.append("## 5. Centros con superproduccion documentada")
lineas.append("")
lineas.append("Estos centros operaron por encima de su capacidad maxima autorizada (DS biomasa teorica):")
lineas.append("")
lineas.append("| centro | zona_mf | ACS | biomasa_DS_t | produccion_real_t | exceso_t | utilizacion_% |")
lineas.append("|---|---|---|---:|---:|---:|---:|")
for r in sorted(con_real, key=lambda x: float(x["diferencia_t"]) if x["diferencia_t"] not in ("", None) else 0):
    if r["diferencia_t"] not in ("", None) and float(r["diferencia_t"]) < 0:
        lineas.append(f"| {r['nombre_centro'][:40]} | {r['zona_mf']} | {r['acs']} | {r['biomasa_teorica_autorizada_t']} | {r['produccion_real_t']} | {abs(float(r['diferencia_t'])):,.2f} | {r['utilizacion_capacidad_pct']}% |")
lineas.append("")

lineas.append("## 6. Limites PRS (produccion maxima autorizada por ACS)")
lineas.append("")
lineas.append(f"- Registros PRS (ACS x periodo): {len(prs_by_acs_per)}")
lineas.append(f"- Periodos PRS: 2025-11, 2026-05, 2026-10")
lineas.append("")
lineas.append("El cruce DS vs PRS por ACS ya se encuentra en:")
lineas.append("  `salidas/verificacion/densidades/analisis_cruce/acs_2026_05_ds_prs.csv`")
lineas.append("")
lineas.append("ACS con sobre-capacidad potencial (peces DS > limite PRS): ACS 17A (Hornopiren)")
lineas.append("")

lineas.append("## 7. Limitaciones")
lineas.append("")
lineas.append("- La produccion real solo esta disponible para {n_centros_con_real} centros con informes SNIFA descargados y procesados.")
lineas.append("- Los 231 PDFs de SNIFA en `salidas/verificacion/snifa/pdfs_secuenciales/` contienen adicionales informes de fiscalizacion; su extraccion masiva pendiente ampliaria la cobertura.")
lineas.append("- 789 centros expuestos no tienen informe DS (capacidad autorizada no registrada en estos archivos).")
lineas.append("- El cruce usa `codigo_centro = RNA` como identificador comune entre DS y SNIFA.")
lineas.append("")

lineas.append("## 8. Archivos generados")
lineas.append("")
lineas.append("- `salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv`")
lineas.append("- `salidas/verificacion/snifa/analisis_por_zona.csv`")
lineas.append("- `salidas/verificacion/snifa/analisis_por_acs.csv`")
lineas.append("- `salidas/verificacion/snifa/analisis_por_titular.csv`")
lineas.append("- `salidas/verificacion/snifa/REPORTE_FINAL_real_vs_autorizado.md` (este archivo)")
lineas.append("- `salidas/verificacion/snifa/resumen_cifras_clave.csv`")
lineas.append("")

report_path = os.path.join(OUT, "REPORTE_FINAL_real_vs_autorizado.md")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lineas))

print(f"\nReporte final guardado en: {report_path}")

# Cifras clave CSV
cifras = [
    ("centros_tabla_base", len(read_csv(os.path.join(BASE, 'salidas/verificacion/centros_salmon_acs_zona.csv')))),
    ("centros_con_ds", n_centros_totales),
    ("registros_centro_periodo_ds", len(maestro)),
    ("centros_con_produccion_real_snifa", n_centros_con_real),
    ("biomasa_autorizada_total_t", round(total_biomasa_aut, 2)),
    ("produccion_real_total_t", round(total_prod_real, 2)),
    ("produccion_autorizada_rca_total_t", round(total_prod_aut_rca, 2)),
    ("diferencia_total_t", round(total_diferencia, 2)),
    ("utilizacion_capacidad_ds_pct", round(util_global, 1)),
    ("utilizacion_capacidad_rca_pct", round(util_rca, 1)),
    ("superproduccion_total_t", round(total_superacion, 2)),
    ("centros_con_superproduccion", n_sobre),
]
cifras_path = os.path.join(OUT, "resumen_cifras_clave.csv")
with open(cifras_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["metrica", "valor"])
    for k, v in cifras:
        w.writerow([k, v])
print(f"Cifras clave guardadas en: {cifras_path}")
for k, v in cifras:
    print(f"  {k}: {v}")
