#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integra los datos de producción autorizada vs real de SMITH al cruce maestro.

Lee:
- salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv (cruce existente del lead)
- salidas/verificacion/snifa/integracion_smith_a_lead.csv (datos de SMITH)

Escribe:
- salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv (actualizado)
- salidas/verificacion/snifa/analisis_por_zona.csv (actualizado)
- salidas/verificacion/snifa/analisis_por_acs.csv (actualizado)
- salidas/verificacion/snifa/analisis_por_titular.csv (actualizado)
- salidas/verificacion/snifa/resumen_cifras_clave.csv (actualizado)
- salidas/verificacion/snifa/REPORTE_FINAL_real_vs_autorizado.md (actualizado)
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


def write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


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
# 1. Cargar cruce maestro existente
# ============================================================
maestro_path = os.path.join(OUT, "cruce_maestro_real_vs_autorizado.csv")
maestro = read_csv(maestro_path)
print(f"Cruce maestro existente: {len(maestro)} filas")

# Indexar por codigo_centro
maestro_by_code = {}
for r in maestro:
    code = r["codigo_centro"].strip()
    maestro_by_code.setdefault(code, []).append(r)

# ============================================================
# 2. Cargar datos de integración de SMITH
# ============================================================
smith_path = os.path.join(OUT, "integracion_smith_a_lead.csv")
smith_rows = read_csv(smith_path)
print(f"Datos de SMITH: {len(smith_rows)} filas")

# Indexar SMITH por codigo_centro
smith_by_code = defaultdict(list)
for r in smith_rows:
    code = r["codigo_centro"].strip()
    smith_by_code[code].append(r)

# ============================================================
# 3. Identificar centros nuevos (en SMITH pero no en mi cruce maestro)
# ============================================================
maestro_codes = set(maestro_by_code.keys())
smith_codes = set(smith_by_code.keys())
nuevos_codes = smith_codes - maestro_codes
comun_codes = smith_codes & maestro_codes

print(f"\nCentros en común: {len(comun_codes)}")
print(f"Centros nuevos de SMITH: {len(nuevos_codes)}")
for c in sorted(nuevos_codes):
    print(f"  Nuevo: {c} - {smith_by_code[c][0].get('nombre_centro', '')} - zona: {smith_by_code[c][0].get('zona_mf', '')}")

# ============================================================
# 4. Actualizar filas existentes con datos de SMITH (centros en común)
# ============================================================
for code in comun_codes:
    smith_entries = smith_by_code[code]
    maestro_entries = maestro_by_code[code]
    for m_row in maestro_entries:
        # Buscar la entrada de SMITH que corresponda al mismo ciclo/período
        # Si hay múltiples, tomar la primera (o la que coincida por fecha)
        smith_entry = smith_entries[0]
        # Actualizar producción autorizada RCA si está vacía en el cruce maestro
        if not m_row.get("produccion_autorizada_rca_t") and smith_entry.get("produccion_autorizada_rca_t"):
            m_row["produccion_autorizada_rca_t"] = smith_entry["produccion_autorizada_rca_t"]
            m_row["fuente_produccion_real"] = smith_entry.get("fuente_rca", "") or m_row.get("fuente_produccion_real", "")
        # Actualizar producción real si está vacía
        if not m_row.get("produccion_real_t") and smith_entry.get("produccion_biomasa_t"):
            m_row["produccion_real_t"] = smith_entry["produccion_biomasa_t"]
            m_row["tiene_produccion_real"] = "si"
        # Actualizar diferencia y utilización si tenemos ambos
        bio_aut = num(m_row.get("biomasa_teorica_autorizada_t", ""))
        prod_real = num(m_row.get("produccion_real_t", ""))
        if bio_aut and prod_real:
            dif = bio_aut - prod_real
            m_row["diferencia_t"] = round(dif, 2)
            m_row["utilizacion_capacidad_pct"] = round(prod_real / bio_aut * 100, 2)
        # Actualizar superación de SMITH
        if smith_entry.get("superacion_t"):
            m_row["superacion_ton"] = smith_entry["superacion_t"]
            m_row["superacion_pct"] = smith_entry["superacion_pct"]
        # Actualizar período SNIFA si está vacío
        if not m_row.get("periodo_snifa") and smith_entry.get("ciclo_inicio") and smith_entry.get("ciclo_fin"):
            m_row["periodo_snifa"] = f"{smith_entry['ciclo_inicio']} al {smith_entry['ciclo_fin']}"

# ============================================================
# 5. Agregar filas nuevas para centros que solo están en SMITH
# ============================================================
# Necesitamos la tabla de centros para obtener zona_mf, titular, etc.
centros_path = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
centros_raw = read_csv(centros_path)
centros = {}
for r in centros_raw:
    code = r["codigo_centro"].strip()
    if code not in centros:
        centros[code] = r

nuevas_filas = []
for code in sorted(nuevos_codes):
    smith_entries = smith_by_code[code]
    cen = centros.get(code, {})
    for smith_entry in smith_entries:
        prod_real = num(smith_entry.get("produccion_biomasa_t", ""))
        prod_aut_rca = num(smith_entry.get("produccion_autorizada_rca_t", ""))
        superacion_t = num(smith_entry.get("superacion_t", ""))
        superacion_pct = num(smith_entry.get("superacion_pct", ""))
        biomasa_aut = num(smith_entry.get("limite_autorizado_t", ""))

        # Diferencia y utilización usando el límite de SMITH como capacidad autorizada
        diferencia = None
        utilizacion = None
        if biomasa_aut and prod_real:
            diferencia = biomasa_aut - prod_real
            utilizacion = prod_real / biomasa_aut * 100

        nuevas_filas.append({
            "codigo_centro": code,
            "nombre_centro": smith_entry.get("nombre_centro", "") or cen.get("nombre_centro", "") or f"Centro {code}",
            "titular": smith_entry.get("titular", "") or cen.get("titular", "") or "",
            "zona_mf": smith_entry.get("zona_mf", "") or cen.get("zona_mf", "") or "",
            "acs": smith_entry.get("acs", "") or cen.get("acs", "") or "",
            "region": cen.get("region", "") or "",
            "comuna": cen.get("comuna", "") or "",
            "periodo_ds": "",
            "peces_autorizados": "",
            "peso_cosecha_kg": "",
            "biomasa_teorica_autorizada_t": round(biomasa_aut, 2) if biomasa_aut is not None else "",
            "especie_ds": "",
            "archivo_ds": "",
            "produccion_autorizada_rca_t": round(prod_aut_rca, 2) if prod_aut_rca is not None else "",
            "produccion_real_t": round(prod_real, 2) if prod_real is not None else "",
            "produccion_cosechada_t": smith_entry.get("biomasa_cosechada_t", "") or "",
            "produccion_mortalidad_t": smith_entry.get("mortalidad_t", "") or "",
            "periodo_snifa": f"{smith_entry.get('ciclo_inicio', '')} al {smith_entry.get('ciclo_fin', '')}",
            "diferencia_t": round(diferencia, 2) if diferencia is not None else "",
            "utilizacion_capacidad_pct": round(utilizacion, 2) if utilizacion is not None else "",
            "superacion_ton": round(superacion_t, 2) if superacion_t is not None else "",
            "superacion_pct": round(superacion_pct, 2) if superacion_pct is not None else "",
            "fuente_capacidad": "SNIFA (RCA vía UnidadFiscalizable)",
            "fuente_produccion_real": smith_entry.get("fuente_rca", "") or "",
            "tiene_ds": "si" if biomasa_aut is not None else "no",
            "tiene_produccion_real": "si" if prod_real is not None else "no",
        })

# Agregar nuevas filas al maestro
maestro.extend(nuevas_filas)

# Reordenar
maestro.sort(key=lambda r: (
    r["zona_mf"] or "",
    r["acs"] or "",
    r["codigo_centro"],
    r["periodo_ds"],
))

fieldnames = [
    "codigo_centro", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna",
    "periodo_ds", "peces_autorizados", "peso_cosecha_kg", "biomasa_teorica_autorizada_t",
    "especie_ds", "archivo_ds",
    "produccion_autorizada_rca_t", "produccion_real_t",
    "produccion_cosechada_t", "produccion_mortalidad_t", "periodo_snifa",
    "diferencia_t", "utilizacion_capacidad_pct",
    "superacion_ton", "superacion_pct",
    "fuente_capacidad", "fuente_produccion_real",
    "tiene_ds", "tiene_produccion_real",
]
write_csv(maestro_path, fieldnames, maestro)

n_total = len(maestro)
n_con_real = sum(1 for r in maestro if r["tiene_produccion_real"] == "si")
n_sobre = sum(1 for r in maestro if r["diferencia_t"] not in ("", None) and float(r["diferencia_t"]) < 0)
print(f"\n=== CRUCE MAESTRO ACTUALIZADO ===")
print(f"Filas totales: {n_total}")
print(f"Con producción real: {n_con_real}")
print(f"Con superproducción (diferencia < 0): {n_sobre}")
print(f"Guardado en: {maestro_path}")

# ============================================================
# 6. Regenerar análisis por zona, ACS, titular
# ============================================================
def agregar(campo, valor_func):
    agg = defaultdict(lambda: {"n_centros": 0, "n_con_real": 0, "biomasa_aut": 0.0,
                                "prod_real": 0.0, "diferencia": 0.0, "centros": set(),
                                "n_sobre": 0})
    for r in maestro:
        v = valor_func(r)
        if v is None or v == "":
            v = "Sin " + campo
        a = agg[v]
        a["n_centros"] += 1
        a["centros"].add(r["codigo_centro"])
        if r["tiene_produccion_real"] == "si":
            a["n_con_real"] += 1
        try: a["biomasa_aut"] += float(r["biomasa_teorica_autorizada_t"])
        except: pass
        try: a["prod_real"] += float(r["produccion_real_t"])
        except: pass
        try: a["diferencia"] += float(r["diferencia_t"])
        except: pass
        try:
            if r["diferencia_t"] not in ("", None) and float(r["diferencia_t"]) < 0:
                a["n_sobre"] += 1
        except: pass
    return agg

# Por zona
por_zona = agregar("zona", lambda r: r["zona_mf"])
out_zona = os.path.join(OUT, "analisis_por_zona.csv")
with open(out_zona, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["zona_mf", "n_centros", "centros_unicos", "n_con_produccion_real",
                "biomasa_autorizada_total_t", "produccion_real_total_t",
                "diferencia_total_t", "utilizacion_media_pct", "centros_con_superproduccion"])
    for z in sorted(por_zona.keys(), key=lambda x: -por_zona[x]["n_centros"]):
        a = por_zona[z]
        n_c = a["n_con_real"]
        util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
        w.writerow([z, a["n_centros"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["diferencia"], 2), round(util, 2), a["n_sobre"]])
print(f"Analisis por zona: {out_zona}")

# Por ACS
por_acs = agregar("acs", lambda r: r["acs"])
out_acs = os.path.join(OUT, "analisis_por_acs.csv")
with open(out_acs, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["acs", "n_centros", "centros_unicos", "n_con_produccion_real",
                "biomasa_autorizada_total_t", "produccion_real_total_t",
                "diferencia_total_t", "utilizacion_media_pct", "centros_con_superproduccion"])
    for a_ in sorted(por_acs.keys(), key=lambda x: -por_acs[x]["n_centros"]):
        a = por_acs[a_]
        n_c = a["n_con_real"]
        util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
        w.writerow([a_, a["n_centros"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["diferencia"], 2), round(util, 2), a["n_sobre"]])
print(f"Analisis por ACS: {out_acs}")

# Por titular
por_tit = agregar("titular", lambda r: r["titular"])
out_tit = os.path.join(OUT, "analisis_por_titular.csv")
with open(out_tit, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["titular", "n_centros", "centros_unicos", "n_con_produccion_real",
                "biomasa_autorizada_total_t", "produccion_real_total_t",
                "diferencia_total_t", "utilizacion_media_pct", "centros_con_superproduccion"])
    for t in sorted(por_tit.keys(), key=lambda x: -por_tit[x]["n_centros"]):
        a = por_tit[t]
        n_c = a["n_con_real"]
        util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
        w.writerow([t, a["n_centros"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["diferencia"], 2), round(util, 2), a["n_sobre"]])
print(f"Analisis por titular: {out_tit}")

# ============================================================
# 7. Regenerar cifras clave
# ============================================================
total_biomasa = sum(float(r["biomasa_teorica_autorizada_t"]) for r in maestro
                    if r["biomasa_teorica_autorizada_t"] not in ("", None))
total_real = sum(float(r["produccion_real_t"]) for r in maestro
                 if r["produccion_real_t"] not in ("", None))
total_aut_rca = sum(float(r["produccion_autorizada_rca_t"]) for r in maestro
                    if r["produccion_autorizada_rca_t"] not in ("", None))
total_dif = sum(float(r["diferencia_t"]) for r in maestro
                if r["diferencia_t"] not in ("", None))
total_sup = sum(float(r["superacion_ton"]) for r in maestro
                if r["superacion_ton"] not in ("", None) and float(r["superacion_ton"]) > 0)
n_sobre_final = sum(1 for r in maestro if r["diferencia_t"] not in ("", None) and float(r["diferencia_t"]) < 0)
util_global = (total_real / total_biomasa * 100) if total_biomasa else 0
util_rca = (total_real / total_aut_rca * 100) if total_aut_rca else 0
n_centros_totales = len(set(r["codigo_centro"] for r in maestro))
n_centros_con_real = len(set(r["codigo_centro"] for r in maestro if r["tiene_produccion_real"] == "si"))

cifras = [
    ("centros_tabla_base", len(centros)),
    ("centros_con_ds", n_centros_totales),
    ("registros_centro_periodo_ds", n_total),
    ("centros_con_produccion_real_snifa", n_centros_con_real),
    ("biomasa_autorizada_total_t", round(total_biomasa, 2)),
    ("produccion_real_total_t", round(total_real, 2)),
    ("produccion_autorizada_rca_total_t", round(total_aut_rca, 2)),
    ("diferencia_total_t", round(total_dif, 2)),
    ("utilizacion_capacidad_ds_pct", round(util_global, 1)),
    ("utilizacion_capacidad_rca_pct", round(util_rca, 1)),
    ("superproduccion_total_t", round(total_sup, 2)),
    ("centros_con_superproduccion", n_sobre_final),
]
cifras_path = os.path.join(OUT, "resumen_cifras_clave.csv")
with open(cifras_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["metrica", "valor"])
    for k, v in cifras:
        w.writerow([k, v])

print(f"\n=== CIFRAS CLAVE ACTUALIZADAS ===")
for k, v in cifras:
    print(f"  {k}: {v}")

# ============================================================
# 8. Regenerar reporte markdown
# ============================================================
lineas = []
lineas.append("# Reporte Final: Produccion Real (SNIFA) vs Produccion Maxima Autorizada (DS + PRS)")
lineas.append("")
lineas.append("**Proyecto:** IFOP Seguimiento CTD / objetivo_4")
lineas.append("**Fecha:** 2026-12-20")
lineas.append("**Fuentes:** Densidades de siembra IFOP (DS), SNIFA Informes de Fiscalizacion Ambiental (PDFs + UnidadFiscalizable via SMITH), Limites PRS")
lineas.append("")

lineas.append("## 1. Alcance y cobertura")
lineas.append("")
lineas.append(f"- Centros salmoneros en tabla base: {len(centros)}")
lineas.append(f"- Centros con datos de densidad de siembra (capacidad autorizada): {n_centros_totales}")
lineas.append(f"- Registros centro x periodo con DS: {n_total}")
lineas.append(f"- Centros con produccion real extraida de SNIFA (PDFs + UnidadFiscalizable via SMITH): {n_centros_con_real}")
lineas.append(f"- Periodos cubiertos por DS: 2025-11, 2026-05")
lineas.append("")

lineas.append("## 2. Capacidad maxima autorizada (DS - Densidades de Siembra IFOP)")
lineas.append("")
lineas.append(f"- Biomasa teorica total autorizada: **{total_biomasa:,.2f} t**")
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
    try:
        p = float(r["peces_autorizados"]) if r["peces_autorizados"] not in ("", None) else 0
        ds_por_zona[z]["peces"] += p
    except: pass
for z in sorted(ds_por_zona.keys(), key=lambda x: -ds_por_zona[x]["biomasa"]):
    d = ds_por_zona[z]
    lineas.append(f"| {z} | {d['n']} | {d['biomasa']:,.2f} | {d['peces']:,.0f} |")
lineas.append("")

lineas.append("## 3. Produccion real (SNIFA - Informes de Fiscalizacion Ambiental)")
lineas.append("")
lineas.append(f"- Produccion real total (centros con dato SNIFA): **{total_real:,.2f} t**")
lineas.append(f"- Produccion autorizada RCA (centros con dato SNIFA): **{total_aut_rca:,.2f} t**")
lineas.append(f"- Diferencia (DS biomasa autorizada - produccion real): **{total_dif:,.2f} t**")
lineas.append(f"- Utilizacion de capacidad autorizada (DS): **{util_global:.1f} %**")
lineas.append(f"- Utilizacion de capacidad autorizada (RCA): **{util_rca:.1f} %**")
lineas.append(f"- Superproduccion total documentada: **{total_sup:,.2f} t**")
lineas.append(f"- Centros con superproduccion (produccion real > capacidad DS): **{n_sobre_final}**")
lineas.append("")

lineas.append("### Detalle de centros con produccion real (SNIFA)")
lineas.append("")
lineas.append("| codigo_centro | centro | zona_mf | ACS | periodo DS | biomasa_DS_t | produccion_real_t | diferencia_t | utilizacion_% | superacion_t |")
lineas.append("|---|---|---|---|---|---:|---:|---:|---:|---:|")
con_real_rows = [r for r in maestro if r["tiene_produccion_real"] == "si"]
for r in sorted(con_real_rows, key=lambda x: -float(x["produccion_real_t"]) if x["produccion_real_t"] not in ("", None) else 0):
    lineas.append(f"| {r['codigo_centro']} | {r['nombre_centro'][:40]} | {r['zona_mf'] or '-'} | {r['acs'] or '-'} | {r['periodo_ds'] or '-'} | {r['biomasa_teorica_autorizada_t'] or '-'} | {r['produccion_real_t']} | {r['diferencia_t'] or '-'} | {r['utilizacion_capacidad_pct'] or '-'} | {r['superacion_ton'] or '-'} |")
lineas.append("")

lineas.append("## 4. Analisis por zona (centros con produccion real SNIFA)")
lineas.append("")
lineas.append("| zona_mf | centros_con_real | biomasa_DS_t | produccion_real_t | diferencia_t | utilizacion_% | centros_sobreproduccion |")
lineas.append("|---|---:|---:|---:|---:|---:|---:|")
for z in sorted(por_zona.keys(), key=lambda x: -por_zona[x]["prod_real"]):
    a = por_zona[z]
    if a["n_con_real"] == 0:
        continue
    util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
    lineas.append(f"| {z} | {a['n_con_real']} | {a['biomasa_aut']:,.2f} | {a['prod_real']:,.2f} | {a['diferencia']:,.2f} | {util:.1f}% | {a['n_sobre']} |")
lineas.append("")

lineas.append("## 5. Centros con superproduccion documentada")
lineas.append("")
lineas.append("Estos centros operaron por encima de su capacidad maxima autorizada (DS biomasa teorica):")
lineas.append("")
lineas.append("| centro | zona_mf | ACS | biomasa_DS_t | produccion_real_t | exceso_t | utilizacion_% |")
lineas.append("|---|---|---|---:|---:|---:|---:|")
for r in sorted(con_real_rows, key=lambda x: float(x["diferencia_t"]) if x["diferencia_t"] not in ("", None) else 0):
    if r["diferencia_t"] not in ("", None) and float(r["diferencia_t"]) < 0:
        lineas.append(f"| {r['nombre_centro'][:40]} | {r['zona_mf']} | {r['acs']} | {r['biomasa_teorica_autorizada_t']} | {r['produccion_real_t']} | {abs(float(r['diferencia_t'])):,.2f} | {r['utilizacion_capacidad_pct']}% |")
lineas.append("")

lineas.append("## 6. Limites PRS (produccion maxima autorizada por ACS)")
lineas.append("")
lineas.append("El cruce DS vs PRS por ACS ya se encuentra en:")
lineas.append("  `salidas/verificacion/densidades/analisis_cruce/acs_2026_05_ds_prs.csv`")
lineas.append("")
lineas.append("ACS con sobre-capacidad potencial (peces DS > limite PRS): ACS 17A (Hornopiren)")
lineas.append("")

lineas.append("## 7. Limitaciones")
lineas.append("")
lineas.append("- La produccion real solo esta disponible para centros con informes SNIFA descargados y procesados.")
lineas.append("- De 231 PDFs de SNIFA descargados, solo 20 contenian tabla de produccion extraible.")
lineas.append("- 789 centros expuestos no tienen informe DS (capacidad autorizada no registrada).")
lineas.append("- El cruce usa codigo_centro = RNA como identificador entre DS y SNIFA.")
lineas.append("- La cuota de descarga de SNIFA estuvo agotada (HTTP 429) durante la sesion de SMITH; se reintentara manana.")
lineas.append("")

lineas.append("## 8. Archivos generados")
lineas.append("")
lineas.append("- `salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv`")
lineas.append("- `salidas/verificacion/snifa/analisis_por_zona.csv`")
lineas.append("- `salidas/verificacion/snifa/analisis_por_acs.csv`")
lineas.append("- `salidas/verificacion/snifa/analisis_por_titular.csv`")
lineas.append("- `salidas/verificacion/snifa/REPORTE_FINAL_real_vs_autorizado.md`")
lineas.append("- `salidas/verificacion/snifa/resumen_cifras_clave.csv`")
lineas.append("")

report_path = os.path.join(OUT, "REPORTE_FINAL_real_vs_autorizado.md")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lineas))

print(f"\nReporte final guardado en: {report_path}")
print("\n=== INTEGRACION DE DATOS SMITH COMPLETADA ===")
