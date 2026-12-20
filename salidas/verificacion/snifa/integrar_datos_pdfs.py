#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integra los datos de produccion real extraidos de PDFs SNIFA al cruce maestro.

1. Lee cruce_maestro_real_vs_autorizado.csv (ya tiene 4 centros con SNIFA previa)
2. Lee produccion_real_extraida_pdfs.csv (20 centros con produccion real de PDFs)
3. Para centros con DS + produccion real de PDFs: actualiza produccion_real con dato del PDF
4. Para centros sin DS pero con produccion real de PDFs: agrega filas nuevas (biomasa_DS vacia)
5. Regenera cruce_maestro_real_vs_autorizado.csv completo
6. Regenera analisis_por_zona, analisis_por_acs, analisis_por_titular
7. Regenera REPORTE_FINAL y resumen_cifras_clave

Prioridad: si un centro tiene produccion real tanto en SNIFA previa como en PDFs,
se usa el dato del PDF (extraccion directa del documento original).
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
# 1. Cargar datos base
# ============================================================
# Tabla de centros (zona_mf, acs, titular, region, comuna)
centros_path = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
centros_raw = read_csv(centros_path)
centros = {}
for r in centros_raw:
    code = r["codigo_centro"].strip()
    if code not in centros or (not centros[code].get("zona_mf") and r.get("zona_mf")):
        centros[code] = {
            "nombre_centro": r.get("nombre_centro", "") or f"Centro {code}",
            "titular": r.get("titular", "") or "",
            "zona_mf": r.get("zona_mf", "") or "",
            "acs": r.get("acs", "") or "",
            "region": r.get("region", "") or "",
            "comuna": r.get("comuna", "") or "",
        }

# DS por (codigo_centro, periodo)
ds_path = os.path.join(BASE, "salidas/verificacion/densidades/ds_por_centro.csv")
ds_rows = read_csv(ds_path)
ds_by_center_period = defaultdict(list)
for r in ds_rows:
    code = r["codigo_centro"].strip()
    per = r["periodo"].strip()
    peces = num(r.get("peces_a_sembrar", ""))
    peso = num(r.get("peso_cosecha_kg", ""))
    biomasa = num(r.get("biomasa_ciclo_t", ""))
    if biomasa is None and peces and peso:
        biomasa = peces * peso / 1000.0
    ds_by_center_period[(code, per)].append({
        "peces_autorizados": peces,
        "peso_cosecha_kg": peso,
        "biomasa_teorica_t": biomasa,
        "especie": r.get("especie", "") or "",
        "archivo_ds": r.get("archivo", "") or "",
    })

print(f"Centros base: {len(centros)}")
print(f"Combinaciones DS (centro, periodo): {len(ds_by_center_period)}")

# ============================================================
# 2. Cargar produccion real SNIFA previa
# ============================================================
snifa_path = os.path.join(BASE, "salidas/verificacion/densidades/snifa_produccion_real_por_centro.csv")
snifa_rows = read_csv(snifa_path)
snifa_by_rna = {}
for r in snifa_rows:
    rna = r.get("rna", "").strip()
    if rna:
        snifa_by_rna[rna] = r
print(f"Registros SNIFA previa: {len(snifa_rows)}")

# ============================================================
# 3. Cargar produccion real de PDFs (extraccion nueva)
# ============================================================
pdfs_path = os.path.join(OUT, "produccion_real_extraida_pdfs.csv")
pdfs_rows = read_csv(pdfs_path)
pdfs_by_rna = {}
for r in pdfs_rows:
    rna = r.get("rna", "").strip()
    if rna and r.get("produccion_real_ton", "") not in ("", None):
        # Si ya hay uno por este RNA, quedarnos con el de estado exito
        existente = pdfs_by_rna.get(rna)
        if existente is None or r.get("estado_extraccion") == "exito":
            pdfs_by_rna[rna] = r
print(f"Registros PDFs con produccion real (unicos por RNA): {len(pdfs_by_rna)}")

# ============================================================
# 4. Construir cruce maestro integrado
# ============================================================
maestro = []

# 4a. Para cada centro con DS, crear fila por periodo
ds_keys = sorted(ds_by_center_period.keys())
for key in ds_keys:
    code, per = key
    ds_list = ds_by_center_period[key]
    cen = centros.get(code, {})
    dr = ds_list[0]
    biomasa_autorizada = dr["biomasa_teorica_t"]
    peces_autorizados = dr["peces_autorizados"]
    peso_cosecha = dr["peso_cosecha_kg"]
    especie = dr["especie"]
    archivo_ds = dr["archivo_ds"]

    # Buscar produccion real: prioridad PDFs, luego SNIFA previa
    prod_real = None
    prod_autorizada_rca = None
    prod_cosechada = None
    prod_mortalidad = None
    superacion_ton = None
    superacion_pct = None
    fuente_snifa = ""
    periodo_snifa = ""

    if code in pdfs_by_rna:
        pm = pdfs_by_rna[code]
        prod_real = num(pm.get("produccion_real_ton", ""))
        prod_autorizada_rca = num(pm.get("prod_autorizada_ton", ""))
        prod_cosechada = num(pm.get("biomasa_cosechada_ton", ""))
        prod_mortalidad = num(pm.get("mortalidad_total_ton", ""))
        superacion_ton = num(pm.get("superacion_ton", ""))
        superacion_pct = num(pm.get("superacion_pct", ""))
        fuente_snifa = "SNIFA PDF (" + pm.get("archivo_pdf", "") + ")"
        periodo_snifa = pm.get("periodo_analisis", "") or ""
    elif code in snifa_by_rna:
        sm = snifa_by_rna[code]
        prod_real = num(sm.get("prod_real", ""))
        prod_autorizada_rca = num(sm.get("prod_autorizada", ""))
        prod_cosechada = num(sm.get("prod_cosechada", ""))
        prod_mortalidad = num(sm.get("prod_mortalidad", ""))
        superacion_ton = num(sm.get("superacion", ""))
        superacion_pct = num(sm.get("superacion_pct", ""))
        fuente_snifa = sm.get("fuente", "") or ""
        periodo_snifa = sm.get("periodo", "") or ""

    # Diferencia y utilizacion
    diferencia = None
    utilizacion_pct = None
    if biomasa_autorizada is not None and prod_real is not None:
        diferencia = biomasa_autorizada - prod_real
        utilizacion_pct = prod_real / biomasa_autorizada * 100.0
    elif prod_autorizada_rca is not None and prod_real is not None:
        diferencia = prod_autorizada_rca - prod_real
        utilizacion_pct = prod_real / prod_autorizada_rca * 100.0

    maestro.append({
        "codigo_centro": code,
        "nombre_centro": cen.get("nombre_centro", ""),
        "titular": cen.get("titular", ""),
        "zona_mf": cen.get("zona_mf", ""),
        "acs": cen.get("acs", ""),
        "region": cen.get("region", ""),
        "comuna": cen.get("comuna", ""),
        "periodo_ds": per,
        "peces_autorizados": peces_autorizados if peces_autorizados is not None else "",
        "peso_cosecha_kg": peso_cosecha if peso_cosecha is not None else "",
        "biomasa_teorica_autorizada_t": round(biomasa_autorizada, 2) if biomasa_autorizada is not None else "",
        "especie_ds": especie,
        "archivo_ds": archivo_ds,
        "produccion_autorizada_rca_t": round(prod_autorizada_rca, 2) if prod_autorizada_rca is not None else "",
        "produccion_real_t": round(prod_real, 2) if prod_real is not None else "",
        "produccion_cosechada_t": round(prod_cosechada, 2) if prod_cosechada is not None else "",
        "produccion_mortalidad_t": round(prod_mortalidad, 2) if prod_mortalidad is not None else "",
        "periodo_snifa": periodo_snifa,
        "diferencia_t": round(diferencia, 2) if diferencia is not None else "",
        "utilizacion_capacidad_pct": round(utilizacion_pct, 2) if utilizacion_pct is not None else "",
        "superacion_ton": round(superacion_ton, 2) if superacion_ton is not None else "",
        "superacion_pct": round(superacion_pct, 2) if superacion_pct is not None else "",
        "fuente_capacidad": "DS (Informe IFOP Densidades de Siembra)",
        "fuente_produccion_real": fuente_snifa if fuente_snifa else ("SNIFA" if (code in snifa_by_rna or code in pdfs_by_rna) else ""),
        "tiene_ds": "si",
        "tiene_produccion_real": "si" if prod_real is not None else "no",
    })

# 4b. Agregar centros que tienen produccion real de PDFs pero NO tienen DS
ds_codes = set(k[0] for k in ds_keys)
for rna, pm in pdfs_by_rna.items():
    if rna in ds_codes:
        continue  # Ya manejado arriba
    cen = centros.get(rna, {})
    prod_real = num(pm.get("produccion_real_ton", ""))
    prod_autorizada_rca = num(pm.get("prod_autorizada_ton", ""))
    prod_cosechada = num(pm.get("biomasa_cosechada_ton", ""))
    prod_mortalidad = num(pm.get("mortalidad_total_ton", ""))
    superacion_ton = num(pm.get("superacion_ton", ""))
    superacion_pct = num(pm.get("superacion_pct", ""))
    fuente_snifa = "SNIFA PDF (" + pm.get("archivo_pdf", "") + ")"
    periodo_snifa = pm.get("periodo_analisis", "") or ""

    # Sin DS: biomasa autorizada vacia, diferencia no calculable
    diferencia = None
    utilizacion_pct = None

    maestro.append({
        "codigo_centro": rna,
        "nombre_centro": cen.get("nombre_centro", pm.get("nombre_centro", f"Centro {rna}")),
        "titular": cen.get("titular", pm.get("titular", "")),
        "zona_mf": cen.get("zona_mf", ""),
        "acs": cen.get("acs", pm.get("acs", "")),
        "region": cen.get("region", pm.get("region", "")),
        "comuna": cen.get("comuna", pm.get("comuna", "")),
        "periodo_ds": "",
        "peces_autorizados": "",
        "peso_cosecha_kg": "",
        "biomasa_teorica_autorizada_t": "",
        "especie_ds": "",
        "archivo_ds": "",
        "produccion_autorizada_rca_t": round(prod_autorizada_rca, 2) if prod_autorizada_rca is not None else "",
        "produccion_real_t": round(prod_real, 2) if prod_real is not None else "",
        "produccion_cosechada_t": round(prod_cosechada, 2) if prod_cosechada is not None else "",
        "produccion_mortalidad_t": round(prod_mortalidad, 2) if prod_mortalidad is not None else "",
        "periodo_snifa": periodo_snifa,
        "diferencia_t": "",
        "utilizacion_capacidad_pct": "",
        "superacion_ton": round(superacion_ton, 2) if superacion_ton is not None else "",
        "superacion_pct": round(superacion_pct, 2) if superacion_pct is not None else "",
        "fuente_capacidad": "",
        "fuente_produccion_real": fuente_snifa,
        "tiene_ds": "no",
        "tiene_produccion_real": "si" if prod_real is not None else "no",
    })

# Ordenar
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
out_maestro = os.path.join(OUT, "cruce_maestro_real_vs_autorizado.csv")
write_csv(out_maestro, fieldnames, maestro)

n_total = len(maestro)
n_con_real = sum(1 for r in maestro if r["tiene_produccion_real"] == "si")
n_sobre = sum(1 for r in maestro if r["diferencia_t"] not in ("", None) and float(r["diferencia_t"]) < 0)
print(f"\n=== CRUCE MAESTRO INTEGRADO ===")
print(f"Filas totales: {n_total}")
print(f"Con produccion real: {n_con_real}")
print(f"Con superproduccion (diferencia < 0): {n_sobre}")
print(f"Guardado en: {out_maestro}")

# ============================================================
# 5. Analisis por zona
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
# 6. Cifras clave globales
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

print(f"\n=== CIFRAS CLAVE ===")
for k, v in cifras:
    print(f"  {k}: {v}")
print(f"\nCifras clave guardadas en: {cifras_path}")

# ============================================================
# 7. Reporte markdown
# ============================================================
lineas = []
lineas.append("# Reporte Final: Produccion Real (SNIFA) vs Produccion Maxima Autorizada (DS + PRS)")
lineas.append("")
lineas.append("**Proyecto:** IFOP Seguimiento CTD / objetivo_4")
lineas.append("**Fecha:** 2026-12-20")
lineas.append("**Fuentes:** Densidades de siembra IFOP (DS), SNIFA Informes de Fiscalizacion Ambiental (PDFs descargados), Limites PRS")
lineas.append("")

lineas.append("## 1. Alcance y cobertura")
lineas.append("")
lineas.append(f"- Centros salmoneros en tabla base: **{len(centros)}**")
lineas.append(f"- Centros con datos de densidad de siembra (capacidad autorizada): **{n_centros_totales}**")
lineas.append(f"- Registros centro x periodo con DS: **{n_total}**")
lineas.append(f"- Centros con produccion real extraida de SNIFA (PDFs + previa): **{n_centros_con_real}**")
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
lineas.append("- De 231 PDFs de SNIFA descargados, solo 20 contenían tabla de producción extraíble.")
lineas.append("- 789 centros expuestos no tienen informe DS (capacidad autorizada no registrada).")
lineas.append("- El cruce usa codigo_centro = RNA como identificador entre DS y SNIFA.")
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
print("\n=== INTEGRACION COMPLETADA ===")
