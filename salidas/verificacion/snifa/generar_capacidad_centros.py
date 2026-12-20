#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera archivo consolidado de capacidad productiva autorizada por centro de cultivo.

Combina:
- centros_salmon_acs_zona.csv: identificacion del centro (codigo_centro, titular, zona_mf, acs, region, comuna)
- ds_por_centro.csv: peces autorizados a sembrar, peso cosecha, biomasa teórica por periodo (2025-11, 2026-05)
- snifa_produccion_real_por_centro.csv: producción autorizada por RCA y producción real (9 centros verificados)

Salida:
- salidas/verificacion/snifa/capacidad_productiva_centros.csv
  Columnas: codigo_centro, nombre_centro, titular, zona_mf, acs, region, comuna,
            periodo, peces_autorizados, peso_cosecha_kg, biomasa_teorica_t,
            produccion_autorizada_rca_t, produccion_real_t, diferencia_t,
            fuente_capacidad, fuente_produccion_real

La columna 'produccion_real_t' queda vacía (NA) para los centros que no tienen
informe de fiscalización SNIFA, listo para ser completado cuando llegue la
información de producción real por centro.
"""
import csv
import os
from collections import defaultdict

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
OUT_DIR = os.path.join(BASE, "salidas/verificacion/snifa")
os.makedirs(OUT_DIR, exist_ok=True)

def read(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

def num(s):
    try:
        return float(str(s).replace(".", "").replace(",", "."))
    except Exception:
        return None

# ------------------------------------------------------------------
# 1. Cargar tabla de centros (identificación + zona + ACS)
# ------------------------------------------------------------------
centros_path = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
centros = {}
for r in read(centros_path):
    code = r["codigo_centro"].strip()
    centros[code] = {
        "nombre_centro": r.get("nombre_centro", "") or f"Centro {code}",
        "titular": r.get("titular", "") or "",
        "zona_mf": r.get("zona_mf", "") or "",
        "acs": r.get("acs", "") or "",
        "region": r.get("region", "") or "",
        "comuna": r.get("comuna", "") or "",
    }

print(f"Centros en tabla base: {len(centros)}")

# ------------------------------------------------------------------
# 2. Cargar datos de DS (densidades de siembra)
# ------------------------------------------------------------------
ds_path = os.path.join(BASE, "salidas/verificacion/densidades/ds_por_centro.csv")
ds_rows = read(ds_path)

# Agrupar DS por (codigo_centro, periodo)
ds_by_center = defaultdict(list)
for r in ds_rows:
    code = r["codigo_centro"].strip()
    per = r["periodo"].strip()
    ds_by_center[(code, per)].append(r)

# ------------------------------------------------------------------
# 3. Cargar datos de SNIFA (producción autorizada por RCA y real)
# ------------------------------------------------------------------
snifa_path = os.path.join(BASE, "salidas/verificacion/snifa/snifa_produccion_real_por_centro.csv")
snifa_rows = []
if os.path.exists(snifa_path):
    snifa_rows = read(snifa_path)

snifa_by_rna = {}
for r in snifa_rows:
    rna = r.get("rna", "").strip()
    if rna:
        snifa_by_rna[rna] = r

# ------------------------------------------------------------------
# 4. Construir filas consolidadas
# ------------------------------------------------------------------
consolidado = []

# Para cada centro con datos de DS, crear una fila por periodo
ds_keys = set(ds_by_center.keys())

for (code, per), rows in sorted(ds_by_center.items()):
    cen = centros.get(code, {})
    
    # Tomar el primer registro DS (debería ser único por centro+periodo)
    dr = rows[0]
    peces = num(dr.get("peces_a_sembrar", ""))
    peso = num(dr.get("peso_cosecha_kg", ""))
    biomasa = num(dr.get("biomasa_ciclo_t", "")) if dr.get("biomasa_ciclo_t") else None
    if biomasa is None and peces and peso:
        biomasa = peces * peso / 1000.0
    
    # Buscar información SNIFA por RNA (el RNA es el mismo que codigo_centro en muchos casos)
    snifa = snifa_by_rna.get(code, {})
    prod_autorizada_rca = snifa.get("prod_autorizada", "") or ""
    prod_real = snifa.get("prod_real", "") or ""
    diferencia = ""
    if prod_autorizada_rca and prod_real:
        try:
            diferencia = float(str(prod_autorizada_rca).replace(".", "").replace(",", ".")) - \
                         float(str(prod_real).replace(".", "").replace(",", "."))
        except Exception:
            diferencia = ""
    
    consolidado.append({
        "codigo_centro": code,
        "nombre_centro": cen.get("nombre_centro", ""),
        "titular": cen.get("titular", ""),
        "zona_mf": cen.get("zona_mf", ""),
        "acs": cen.get("acs", ""),
        "region": cen.get("region", ""),
        "comuna": cen.get("comuna", ""),
        "periodo": per,
        "peces_autorizados": dr.get("peces_a_sembrar", ""),
        "peso_cosecha_kg": dr.get("peso_cosecha_kg", ""),
        "biomasa_teorica_t": round(biomasa, 2) if biomasa is not None else "",
        "produccion_autorizada_rca_t": prod_autorizada_rca,
        "produccion_real_t": prod_real,
        "diferencia_t": round(diferencia, 2) if diferencia != "" else "",
        "fuente_capacidad": "DS (Informe IFOP de Densidades de Siembra)" + 
                           ("; SNIFA RCA" if snifa else ""),
        "fuente_produccion_real": "SNIFA (Informe de Fiscalización Ambiental)" if snifa else "",
        "especie": dr.get("especie", ""),
        "archivo_ds": dr.get("archivo", ""),
    })

# También agregar centros que tienen SNIFA pero no DS (para no perderlos)
snifa_codes = set(snifa_by_rna.keys())
ds_codes = set(k[0] for k in ds_keys)
for rna in snifa_codes - ds_codes:
    cen = centros.get(rna, {})
    s = snifa_by_rna[rna]
    consolidado.append({
        "codigo_centro": rna,
        "nombre_centro": cen.get("nombre_centro", s.get("nombre_centro", "")),
        "titular": cen.get("titular", s.get("titular", "")),
        "zona_mf": cen.get("zona_mf", ""),
        "acs": cen.get("acs", ""),
        "region": cen.get("region", ""),
        "comuna": cen.get("comuna", ""),
        "periodo": s.get("periodo", ""),
        "peces_autorizados": "",
        "peso_cosecha_kg": "",
        "biomasa_teorica_t": "",
        "produccion_autorizada_rca_t": s.get("prod_autorizada", ""),
        "produccion_real_t": s.get("prod_real", ""),
        "diferencia_t": "",
        "fuente_capacidad": "SNIFA RCA",
        "fuente_produccion_real": "SNIFA (Informe de Fiscalización Ambiental)",
        "especie": "",
        "archivo_ds": "",
    })

# Ordenar por zona_mf, acs, codigo_centro, periodo
consolidado.sort(key=lambda r: (r["zona_mf"], r["acs"], r["codigo_centro"], r["periodo"]))

# ------------------------------------------------------------------
# 5. Escribir CSV consolidado
# ------------------------------------------------------------------
out_path = os.path.join(OUT_DIR, "capacidad_productiva_centros.csv")
fieldnames = [
    "codigo_centro", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna",
    "periodo", "peces_autorizados", "peso_cosecha_kg", "biomasa_teorica_t",
    "produccion_autorizada_rca_t", "produccion_real_t", "diferencia_t",
    "fuente_capacidad", "fuente_produccion_real", "especie", "archivo_ds"
]

with open(out_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fieldnames)
    w.writeheader()
    for r in consolidado:
        w.writerow(r)

print(f"\nArchivo generado: {out_path}")
print(f"Filas totales: {len(consolidado)}")
print(f"Centros únicos: {len(set(r['codigo_centro'] for r in consolidado))}")
print(f"Con datos DS: {sum(1 for r in consolidado if r['peces_autorizados'])}")
print(f"Con datos SNIFA: {sum(1 for r in consolidado if r['produccion_autorizada_rca_t'])}")
print(f"Con producción real: {sum(1 for r in consolidado if r['produccion_real_t'])}")
print(f"Con sobreproducción: {sum(1 for r in consolidado if r['diferencia_t'] and float(r['diferencia_t']) < 0)}")

# Mostrar resumen por zona
print("\n--- Resumen por zona_mf ---")
zones = defaultdict(lambda: {"centros": set(), "peces": 0, "biomasa": 0.0, "n_desea": 0})
for r in consolidado:
    z = r["zona_mf"] or "Sin zona"
    zones[z]["centros"].add(r["codigo_centro"])
    if r["peces_autorizados"]:
        zones[z]["n_desea"] += 1
        try:
            zones[z]["peces"] += int(str(r["peces_autorizados"]).replace(".", "").replace(",", ""))
        except Exception:
            pass
    if r["biomasa_teorica_t"]:
        try:
            zones[z]["biomasa"] += float(r["biomasa_teorica_t"])
        except Exception:
            pass

for z in sorted(zones.keys(), key=lambda x: -len(zones[x]["centros"])):
    zdata = zones[z]
    print(f"  {z}: {len(zdata['centros'])} centros, {zdata['n_desea']} con DS, "
          f"{zdata['peces']:,} peces, {zdata['biomasa']:,.1f} t biomasa teórica")