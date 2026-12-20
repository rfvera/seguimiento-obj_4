#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integra los datos históricos de densidades de siembra (SMITH) al cruce maestro.

Lee:
- salidas/verificacion/densidades/ds_antiguos_integrar.csv (SMITH, 2.852 filas, 14 períodos 2016-03 a 2024-11)
- salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv (cruce existente del lead, 524 filas)

Escribe:
- salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv (actualizado con filas de DS históricas)
- salidas/verificacion/snifa/analisis_por_zona.csv (actualizado)
- salidas/verificacion/snifa/analisis_por_acs.csv (actualizado)
- salidas/verificacion/snifa/analisis_por_titular.csv (actualizado)
- salidas/verificacion/snifa/resumen_cifras_clave.csv (actualizado)
- salidas/verificacion/snifa/REPORTE_FINAL_real_vs_autorizado.md (actualizado)

NO toca:
- salidas/verificacion/densidades/ds_por_centro.csv (lead, períodos 2025-11 y 2026-05)
- salidas/verificacion/densidades/capacidad_productiva_centros.csv (lead)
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

# ============================================================
# 2. Cargar datos históricos de densidad de siembra (SMITH)
# ============================================================
ds_path = os.path.join(BASE, "salidas/verificacion/densidades/ds_antiguos_integrar.csv")
ds_rows = read_csv(ds_path)
print(f"Datos históricos DS (SMITH): {len(ds_rows)} filas")

# ============================================================
# 3. Convertir filas de DS históricas a formato de cruce maestro
# ============================================================
nuevas_filas = []
for r in ds_rows:
    code = r["codigo_centro"].strip()
    periodo = r["periodo"].strip()
    biomasa = num(r.get("biomasa_teorica_t", ""))
    peces = num(r.get("peces_a_sembrar", ""))
    peso = num(r.get("peso_cosecha_kg", ""))

    # Diferencia y utilización no aplican (no hay producción real)
    nuevas_filas.append({
        "codigo_centro": code,
        "nombre_centro": "",
        "titular": r.get("titular", "") or "",
        "zona_mf": "",
        "acs": r.get("acs", "") or "",
        "region": "",
        "comuna": "",
        "periodo_ds": periodo,
        "peces_autorizados": round(peces, 0) if peces is not None else "",
        "peso_cosecha_kg": round(peso, 2) if peso is not None else "",
        "biomasa_teorica_autorizada_t": round(biomasa, 2) if biomasa is not None else "",
        "especie_ds": r.get("especie", "") or "",
        "archivo_ds": r.get("archivo_origen", "") or "",
        "produccion_autorizada_rca_t": "",
        "produccion_real_t": "",
        "produccion_cosechada_t": "",
        "produccion_mortalidad_t": "",
        "periodo_snifa": "",
        "diferencia_t": "",
        "utilizacion_capacidad_pct": "",
        "superacion_ton": "",
        "superacion_pct": "",
        "fuente_capacidad": "DS (Informe Técnico Densidad de Siembra, IFOP)",
        "fuente_produccion_real": "",
        "tiene_ds": "si",
        "tiene_produccion_real": "no",
    })

print(f"Filas de DS históricas a agregar: {len(nuevas_filas)}")

# ============================================================
# 4. Agregar al cruce maestro
# ============================================================
maestro.extend(nuevas_filas)

maestro.sort(key=lambda r: (
    r["periodo_ds"] or "",
    r["codigo_centro"],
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
n_con_ds = sum(1 for r in maestro if r["tiene_ds"] == "si")
n_con_real = sum(1 for r in maestro if r["tiene_produccion_real"] == "si")
print(f"\n=== CRUCE MAESTRO ACTUALIZADO ===")
print(f"Filas totales: {n_total}")
print(f"Con DS: {n_con_ds}")
print(f"Con producción real: {n_con_real}")
print(f"Guardado en: {maestro_path}")

# ============================================================
# 5. Regenerar análisis por zona, ACS, titular (centros únicos)
# ============================================================
# Para agregados, usamos centros únicos (no filas centro×período)
centros_unicos = {}
for r in maestro:
    code = r["codigo_centro"]
    if code not in centros_unicos:
        centros_unicos[code] = {
            "codigo_centro": code,
            "nombre_centro": r["nombre_centro"] or f"Centro {code}",
            "titular": r["titular"],
            "zona_mf": r["zona_mf"],
            "acs": r["acs"],
            "region": r["region"],
            "comuna": r["comuna"],
            "biomasa_aut": [],
            "prod_real": [],
        }
    if r["biomasa_teorica_autorizada_t"] not in ("", None):
        try:
            centros_unicos[code]["biomasa_aut"].append(float(r["biomasa_teorica_autorizada_t"]))
        except: pass
    if r["tiene_produccion_real"] == "si" and r["produccion_real_t"] not in ("", None):
        try:
            centros_unicos[code]["prod_real"].append(float(r["produccion_real_t"]))
        except: pass

# Por zona
por_zona = defaultdict(lambda: {"n": 0, "centros": set(), "n_con_real": 0, "biomasa_aut": 0.0, "prod_real": 0.0, "n_sobre": 0})
for code, c in centros_unicos.items():
    z = c["zona_mf"] or "Sin zona"
    a = por_zona[z]
    a["n"] += 1
    a["centros"].add(code)
    a["biomasa_aut"] += sum(c["biomasa_aut"])
    a["prod_real"] += sum(c["prod_real"])
    if c["prod_real"]:
        a["n_con_real"] += 1

out_zona = os.path.join(OUT, "analisis_por_zona.csv")
with open(out_zona, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["zona_mf", "n_centros", "centros_unicos", "n_con_produccion_real",
                "biomasa_autorizada_total_t", "produccion_real_total_t",
                "diferencia_total_t", "utilizacion_media_pct", "centros_con_superproduccion"])
    for z in sorted(por_zona.keys(), key=lambda x: -por_zona[x]["n"]):
        a = por_zona[z]
        n_c = a["n_con_real"]
        util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
        w.writerow([z, a["n"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["biomasa_aut"] - a["prod_real"], 2), round(util, 2), a["n_sobre"]])
print(f"Analisis por zona: {out_zona}")

# Por ACS
por_acs = defaultdict(lambda: {"n": 0, "centros": set(), "n_con_real": 0, "biomasa_aut": 0.0, "prod_real": 0.0, "n_sobre": 0})
for code, c in centros_unicos.items():
    a_ = c["acs"] or "Sin acs"
    a = por_acs[a_]
    a["n"] += 1
    a["centros"].add(code)
    a["biomasa_aut"] += sum(c["biomasa_aut"])
    a["prod_real"] += sum(c["prod_real"])
    if c["prod_real"]:
        a["n_con_real"] += 1

out_acs = os.path.join(OUT, "analisis_por_acs.csv")
with open(out_acs, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["acs", "n_centros", "centros_unicos", "n_con_produccion_real",
                "biomasa_autorizada_total_t", "produccion_real_total_t",
                "diferencia_total_t", "utilizacion_media_pct", "centros_con_superproduccion"])
    for a_ in sorted(por_acs.keys(), key=lambda x: -por_acs[x]["n"]):
        a = por_acs[a_]
        n_c = a["n_con_real"]
        util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
        w.writerow([a_, a["n"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["biomasa_aut"] - a["prod_real"], 2), round(util, 2), a["n_sobre"]])
print(f"Analisis por ACS: {out_acs}")

# Por titular
por_tit = defaultdict(lambda: {"n": 0, "centros": set(), "n_con_real": 0, "biomasa_aut": 0.0, "prod_real": 0.0, "n_sobre": 0})
for code, c in centros_unicos.items():
    t = c["titular"] or "Sin titular"
    a = por_tit[t]
    a["n"] += 1
    a["centros"].add(code)
    a["biomasa_aut"] += sum(c["biomasa_aut"])
    a["prod_real"] += sum(c["prod_real"])
    if c["prod_real"]:
        a["n_con_real"] += 1

out_tit = os.path.join(OUT, "analisis_por_titular.csv")
with open(out_tit, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["titular", "n_centros", "centros_unicos", "n_con_produccion_real",
                "biomasa_autorizada_total_t", "produccion_real_total_t",
                "diferencia_total_t", "utilizacion_media_pct", "centros_con_superproduccion"])
    for t in sorted(por_tit.keys(), key=lambda x: -por_tit[x]["n"]):
        a = por_tit[t]
        n_c = a["n_con_real"]
        util = (a["prod_real"] / a["biomasa_aut"] * 100) if a["biomasa_aut"] else 0
        w.writerow([t, a["n"], len(a["centros"]), n_c,
                    round(a["biomasa_aut"], 2), round(a["prod_real"], 2),
                    round(a["biomasa_aut"] - a["prod_real"], 2), round(util, 2), a["n_sobre"]])
print(f"Analisis por titular: {out_tit}")

# ============================================================
# 6. Regenerar cifras clave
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
n_centros_con_ds = len(set(r["codigo_centro"] for r in maestro if r["tiene_ds"] == "si"))

# Cargar tabla base de centros
centros_path = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
centros_raw = read_csv(centros_path)
centros_tabla = {}
for r in centros_raw:
    code = r["codigo_centro"].strip()
    if code not in centros_tabla:
        centros_tabla[code] = r

cifras = [
    ("centros_tabla_base", len(centros_tabla)),
    ("centros_con_ds", n_centros_con_ds),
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

print(f"\n=== INTEGRACIÓN DE DS ANTIGUOS COMPLETADA ===")
