#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Construye el cruce maestro: producción real (SNIFA) vs producción máxima
autorizada (densidades de siembra IFOP) por centro salmonero.

Entradas:
- salidas/verificacion/centros_salmon_acs_zona.csv  (base de centros, zona_mf, acs)
- salidas/verificacion/densidades/ds_por_centro.csv  (capacidad autorizada por periodo)
- salidas/verificacion/densidades/snifa_produccion_real_por_centro.csv  (produccion real SNIFA)
- salidas/verificacion/snifa/produccion_real_extraida_pdfs.csv  (OPCIONAL, del subagente de extraccion)

Salidas:
- salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv
- salidas/verificacion/snifa/analisis_por_zona.csv
- salidas/verificacion/snifa/analisis_por_acs.csv
- salidas/verificacion/snifa/analisis_por_titular.csv
- salidas/verificacion/snifa/analisis_resumen_ejecutivo.md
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
    """Convierte string a float detectando formato europeo o decimal simple.
    
    Reglas:
    - Si tiene coma: formato europeo (1.234,56 -> 1234.56)
    - Si solo tiene punto:
        - 3 digitos despues del ultimo punto -> miles (1.000 -> 1000)
        - 1-2 digitos -> decimal (4.5 -> 4.5)
    """
    if s is None or str(s).strip() == "":
        return None
    s = str(s).strip()
    try:
        if "," in s:
            # Formato europeo: punto=miles, coma=decimal
            return float(s.replace(".", "").replace(",", "."))
        elif "." in s:
            # Solo punto: detectar si es separador de miles o decimal
            partes = s.split(".")
            if len(partes[-1]) == 3:
                # Probable separador de miles
                return float(s.replace(".", ""))
            else:
                # Decimal simple
                return float(s)
        else:
            return float(s)
    except Exception:
        return None


def periodo_sort_key(p):
    # Ordena periodos tipo '2025-11', '2026-05', '2026-10'
    return p


# ---------------------------------------------------------------------------
# 1. Tabla base de centros (zona_mf, acs, region, comuna, titular)
# ---------------------------------------------------------------------------
centros_path = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
centros_raw = read_csv(centros_path)
centros = {}
for r in centros_raw:
    code = r["codigo_centro"].strip()
    # Si hay duplicados, quedarnos con el primero que tenga zona_mf
    if code not in centros or (not centros[code].get("zona_mf") and r.get("zona_mf")):
        centros[code] = {
            "nombre_centro": r.get("nombre_centro", "") or f"Centro {code}",
            "titular": r.get("titular", "") or "",
            "zona_mf": r.get("zona_mf", "") or "",
            "acs": r.get("acs", "") or "",
            "region": r.get("region", "") or "",
            "comuna": r.get("comuna", "") or "",
        }

print(f"Centros en tabla base: {len(centros)}")
print(f"Con zona_mf asignada: {sum(1 for c in centros.values() if c['zona_mf'])}")
print(f"Con acs asignado: {sum(1 for c in centros.values() if c['acs'])}")

# ---------------------------------------------------------------------------
# 2. Densidades de siembra (capacidad maxima autorizada) por centro y periodo
# ---------------------------------------------------------------------------
ds_path = os.path.join(BASE, "salidas/verificacion/densidades/ds_por_centro.csv")
ds_rows = read_csv(ds_path)

# Agrupar DS por (codigo_centro, periodo)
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

print(f"\nRegistros DS: {len(ds_rows)}")
print(f"Combinaciones (centro, periodo) con DS: {len(ds_by_center_period)}")
for per in sorted(set(k[1] for k in ds_by_center_period.keys())):
    n = sum(1 for k in ds_by_center_period if k[1] == per)
    print(f"  {per}: {n} combinaciones")

# ---------------------------------------------------------------------------
# 3. Produccion real SNIFA (ya extraída previamente)
# ---------------------------------------------------------------------------
snifa_path = os.path.join(BASE, "salidas/verificacion/densidades/snifa_produccion_real_por_centro.csv")
snifa_rows = read_csv(snifa_path)
snifa_by_rna = {}
for r in snifa_rows:
    rna = r.get("rna", "").strip()
    if rna:
        snifa_by_rna[rna] = r

print(f"\nRegistros produccion real SNIFA (previa): {len(snifa_rows)}")

# ---------------------------------------------------------------------------
# 4. Produccion real extraida de PDFs (si existe, del subagente)
# ---------------------------------------------------------------------------
pdfs_path = os.path.join(OUT, "produccion_real_extraida_pdfs.csv")
pdfs_rows = read_csv(pdfs_path)
pdfs_by_rna = {}
pdfs_by_id = {}
for r in pdfs_rows:
    rna = r.get("rna", "").strip()
    idd = r.get("id_descarga", "").strip()
    if rna:
        # Si ya hay uno por este RNA, quedarnos con el de estado exito
        existente = pdfs_by_rna.get(rna)
        if existente is None or r.get("estado_extraccion") == "exito":
            pdfs_by_rna[rna] = r
    if idd:
        pdfs_by_id[idd] = r

print(f"Registros produccion real extraida de PDFs: {len(pdfs_rows)}")
print(f"  Unicos por RNA: {len(pdfs_by_rna)}")
print(f"  Unicos por id_descarga: {len(pdfs_by_id)}")

# ---------------------------------------------------------------------------
# 5. Construir cruce maestro
#    Para cada centro en tabla base, para cada periodo con DS:
#    - capacidad autorizada = biomasa_teorica_t (DS)
#    - produccion real = de SNIFA (previa o PDFs) por RNA=codigo_centro
# ---------------------------------------------------------------------------
maestro = []

# Todas las combinaciones (centro, periodo) que tienen DS
ds_keys = sorted(ds_by_center_period.keys())

# Indexar SNIFA por periodo tambien (algunos tienen periodo diferente al DS)
snifa_by_rna_per = defaultdict(dict)
for r in snifa_rows:
    rna = r.get("rna", "").strip()
    per = r.get("periodo", "").strip()
    if rna and per:
        snifa_by_rna_per[rna][per] = r

pdfs_by_rna_per = defaultdict(dict)
for r in pdfs_rows:
    rna = r.get("rna", "").strip()
    per = r.get("periodo_analisis", "").strip()
    if rna and per:
        pdfs_by_rna_per[rna][per] = r

for key in ds_keys:
    code, per = key
    ds_list = ds_by_center_period[key]
    cen = centros.get(code, {})
    # Tomar el primer registro DS (debería ser unico por centro+periodo)
    dr = ds_list[0]
    biomasa_autorizada = dr["biomasa_teorica_t"]
    peces_autorizados = dr["peces_autorizados"]
    peso_cosecha = dr["peso_cosecha_kg"]
    especie = dr["especie"]
    archivo_ds = dr["archivo_ds"]

    # Buscar produccion real SNIFA
    prod_real = None
    prod_autorizada_rca = None
    prod_cosechada = None
    prod_mortalidad = None
    superacion_ton = None
    superacion_pct = None
    fuente_snifa = ""
    periodo_snifa = ""
    snifa_match = None

    # Intentar por codigo_centro == RNA en SNIFA previa
    if code in snifa_by_rna:
        snifa_match = snifa_by_rna[code]
        prod_real = num(snifa_match.get("prod_real", ""))
        prod_autorizada_rca = num(snifa_match.get("prod_autorizada", ""))
        prod_cosechada = num(snifa_match.get("prod_cosechada", ""))
        prod_mortalidad = num(snifa_match.get("prod_mortalidad", ""))
        superacion_ton = num(snifa_match.get("superacion", ""))
        superacion_pct = num(snifa_match.get("superacion_pct", ""))
        fuente_snifa = snifa_match.get("fuente", "") or ""
        periodo_snifa = snifa_match.get("periodo", "") or ""
    # Intentar por codigo_centro == RNA en PDFs extraidos
    elif code in pdfs_by_rna:
        snifa_match = pdfs_by_rna[code]
        prod_real = num(snifa_match.get("produccion_real_ton", ""))
        prod_autorizada_rca = num(snifa_match.get("prod_autorizada_ton", ""))
        prod_cosechada = num(snifa_match.get("biomasa_cosechada_ton", ""))
        prod_mortalidad = num(snifa_match.get("mortalidad_total_ton", ""))
        superacion_ton = num(snifa_match.get("superacion_ton", ""))
        superacion_pct = num(snifa_match.get("superacion_pct", ""))
        fuente_snifa = "SNIFA PDF (" + snifa_match.get("archivo_pdf", "") + ")"
        periodo_snifa = snifa_match.get("periodo_analisis", "") or ""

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
        "fuente_produccion_real": fuente_snifa if fuente_snifa else ("SNIFA" if snifa_match else ""),
        "tiene_ds": "si",
        "tiene_produccion_real": "si" if prod_real is not None else "no",
    })

# Ordenar por zona, acs, centro, periodo
maestro.sort(key=lambda r: (
    r["zona_mf"] or "",
    r["acs"] or "",
    r["codigo_centro"],
    r["periodo_ds"],
))

# ---------------------------------------------------------------------------
# 6. Escribir CSV maestro
# ---------------------------------------------------------------------------
out_maestro = os.path.join(OUT, "cruce_maestro_real_vs_autorizado.csv")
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
with open(out_maestro, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    for r in maestro:
        w.writerow(r)

n_total = len(maestro)
n_con_real = sum(1 for r in maestro if r["tiene_produccion_real"] == "si")
n_sobre = sum(1 for r in maestro if r["diferencia_t"] != "" and float(r["diferencia_t"]) < 0)
print(f"\n=== CRUCE MAESTRO ===")
print(f"Filas totales: {n_total}")
print(f"Con produccion real: {n_con_real}")
print(f"Con superproduccion (diferencia < 0): {n_sobre}")
print(f"Guardado en: {out_maestro}")

# ---------------------------------------------------------------------------
# 7. Analisis por zona_mf
# ---------------------------------------------------------------------------
def agregar(campo, valor_func):
    agg = defaultdict(lambda: {"n_centros": 0, "n_con_real": 0, "biomasa_aut": 0.0,
                                "prod_real": 0.0, "diferencia": 0.0, "centros": set()})
    for r in maestro:
        v = valor_func(r)
        if v is None or v == "":
            continue
        a = agg[v]
        a["n_centros"] += 1
        a["centros"].add(r["codigo_centro"])
        if r["tiene_produccion_real"] == "si":
            a["n_con_real"] += 1
        try:
            a["biomasa_aut"] += float(r["biomasa_teorica_autorizada_t"])
        except Exception:
            pass
        try:
            a["prod_real"] += float(r["produccion_real_t"])
        except Exception:
            pass
        try:
            a["diferencia"] += float(r["diferencia_t"])
        except Exception:
            pass
    return agg

# Por zona
por_zona = agregar("zona_mf", lambda r: r["zona_mf"] or "Sin zona")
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
        n_sobre_z = sum(1 for r in maestro
                        if (r["zona_mf"] or "Sin zona") == z
                        and r["diferencia_t"] != ""
                        and float(r["diferencia_t"]) < 0)
        w.writerow([z, a["n_centros"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["diferencia"], 2), round(util, 2), n_sobre_z])
print(f"\nAnalisis por zona guardado en: {out_zona}")

# Por ACS
por_acs = agregar("acs", lambda r: r["acs"] or "Sin ACS")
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
        n_sobre_a = sum(1 for r in maestro
                        if (r["acs"] or "Sin ACS") == a_
                        and r["diferencia_t"] != ""
                        and float(r["diferencia_t"]) < 0)
        w.writerow([a_, a["n_centros"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["diferencia"], 2), round(util, 2), n_sobre_a])
print(f"Analisis por ACS guardado en: {out_acs}")

# Por titular
por_titular = agregar("titular", lambda r: r["titular"] or "Sin titular")
out_tit = os.path.join(OUT, "analisis_por_titular.csv")
with open(out_tit, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["titular", "n_centros", "centros_unicos", "n_con_produccion_real",
                "biomasa_autorizada_total_t", "produccion_real_total_t",
                "diferencia_total_t", "utilizacion_media_pct", "centros_con_superproduccion"])
    for t in sorted(por_titular.keys(), key=lambda x: -por_titular[x]["n_centros"]):
        a = por_titular[t]
        n_c = a["n_con_real"]
        util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
        n_sobre_t = sum(1 for r in maestro
                        if (r["titular"] or "Sin titular") == t
                        and r["diferencia_t"] != ""
                        and float(r["diferencia_t"]) < 0)
        w.writerow([t, a["n_centros"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["diferencia"], 2), round(util, 2), n_sobre_t])
print(f"Analisis por titular guardado en: {out_tit}")

# ---------------------------------------------------------------------------
# 8. Resumen ejecutivo markdown
# ---------------------------------------------------------------------------
total_biomasa = sum(float(r["biomasa_teorica_autorizada_t"]) for r in maestro
                    if r["biomasa_teorica_autorizada_t"] not in ("", None))
total_real = sum(float(r["produccion_real_t"]) for r in maestro
                 if r["produccion_real_t"] not in ("", None))
total_dif = sum(float(r["diferencia_t"]) for r in maestro
                if r["diferencia_t"] not in ("", None))
n_centros_con_real = len(set(r["codigo_centro"] for r in maestro if r["tiene_produccion_real"] == "si"))
n_centros_totales = len(set(r["codigo_centro"] for r in maestro))
util_global = (total_real / total_biomasa * 100) if total_biomasa else 0

resumen = f"""# Resumen ejecutivo: Produccion real vs Produccion maxima autorizada

## Alcance
- Centros salmoneros en tabla base: {len(centros)}
- Centros con datos de densidades de siembra (capacidad autorizada): {n_centros_totales}
- Periodos cubiertos: 2025-11 y 2026-05 (y adicionales segun SNIFA)
- Centros con produccion real extraida de SNIFA: {n_centros_con_real}

## Capacidad maxima autorizada (DS - Densidades de Siembra IFOP)
- Biomasa teorica total autorizada: {total_biomasa:,.2f} toneladas

## Produccion real (SNIFA - Informes de Fiscalizacion Ambiental)
- Produccion real total (centros con dato): {total_real:,.2f} toneladas
- Diferencia (autorizada - real): {total_dif:,.2f} toneladas
- Utilizacion media de la capacidad autorizada: {util_global:.1f} %

## Superproduccion
- Centros con superproduccion (diferencia < 0): {n_sobre}

## Archivos generados
- cruce_maestro_real_vs_autorizado.csv : cruce centro x periodo
- analisis_por_zona.csv : agregado por zona_mf
- analisis_por_acs.csv : agregado por ACS
- analisis_por_titular.csv : agregado por titular
"""
resumen_path = os.path.join(OUT, "analisis_resumen_ejecutivo.md")
with open(resumen_path, "w", encoding="utf-8") as f:
    f.write(resumen)
print(f"\nResumen ejecutivo guardado en: {resumen_path}")
print(resumen)
