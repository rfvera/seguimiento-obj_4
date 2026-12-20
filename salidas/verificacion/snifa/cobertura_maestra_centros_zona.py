#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera un reporte maestro de cobertura: todos los centros dentro de zonas de
macrofauna (zona_mf), con indicadores de qué datos tienen (DS capacidad,
producción real SNIFA) y qué les falta.

Entradas:
- salidas/verificacion/centros_salmon_acs_zona.csv
- salidas/verificacion/densidades/ds_por_centro.csv
- salidas/verificacion/snifa/cruce_maestro_real_vs_autorizado.csv

Salidas:
- salidas/verificacion/snifa/cobertura_maestra_centros_zona.csv
- salidas/verificacion/snifa/REPORTE_COBERTURA_MAESTRA.md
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
# 1. Cargar tabla base de centros
# ============================================================
centros_path = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
centros_raw = read_csv(centros_path)
centros = {}
for r in centros_raw:
    code = r["codigo_centro"].strip()
    if code not in centros:
        centros[code] = r

# ============================================================
# 2. Cargar DS (capacidad autorizada)
# ============================================================
ds_path = os.path.join(BASE, "salidas/verificacion/densidades/ds_por_centro.csv")
ds_rows = read_csv(ds_path)

# Agregar DS por centro (tomar el último período disponible, o biomasa máxima)
ds_by_center = defaultdict(list)
for r in ds_rows:
    code = r["codigo_centro"].strip()
    per = r["periodo"].strip()
    biomasa = num(r.get("biomasa_ciclo_t", ""))
    peces = num(r.get("peces_a_sembrar", ""))
    peso = num(r.get("peso_cosecha_kg", ""))
    ds_by_center[code].append({
        "periodo": per,
        "peces_autorizados": peces,
        "peso_cosecha_kg": peso,
        "biomasa_teorica_t": biomasa,
        "archivo": r.get("archivo", "") or "",
    })

# Para cada centro con DS, tomar la biomasa máxima entre períodos
ds_best = {}
for code, entries in ds_by_center.items():
    # Ordenar por biomasa descendente, quedarse con la mayor
    valid = [e for e in entries if e["biomasa_teorica_t"] is not None]
    if valid:
        best = max(valid, key=lambda x: x["biomasa_teorica_t"])
        ds_best[code] = best
    else:
        ds_best[code] = entries[0]

print(f"Centros con DS (mejor registro): {len(ds_best)}")

# ============================================================
# 3. Cargar producción real del cruce maestro
# ============================================================
maestro_path = os.path.join(OUT, "cruce_maestro_real_vs_autorizado.csv")
maestro_rows = read_csv(maestro_path)

produccion_real_by_center = {}
for r in maestro_rows:
    code = r["codigo_centro"].strip()
    if r["tiene_produccion_real"] == "si":
        produccion_real_by_center[code] = {
            "produccion_real_t": num(r.get("produccion_real_t", "")),
            "produccion_autorizada_rca_t": num(r.get("produccion_autorizada_rca_t", "")),
            "diferencia_t": num(r.get("diferencia_t", "")),
            "utilizacion_capacidad_pct": num(r.get("utilizacion_capacidad_pct", "")),
            "superacion_ton": num(r.get("superacion_ton", "")),
            "zona_mf": r.get("zona_mf", "") or "",
            "acs": r.get("acs", "") or "",
            "periodo_ds": r.get("periodo_ds", "") or "",
            "fuente_produccion_real": r.get("fuente_produccion_real", "") or "",
        }

print(f"Centros con producción real (SNIFA): {len(produccion_real_by_center)}")

# ============================================================
# 4. Construir reporte maestro de cobertura
# ============================================================
reporte = []

for code, cen in centros.items():
    zona = cen.get("zona_mf", "").strip()
    if not zona:
        continue  # Solo centros dentro de zonas de macrofauna

    tiene_ds = code in ds_best
    tiene_real = code in produccion_real_by_center

    fila = {
        "codigo_centro": code,
        "nombre_centro": cen.get("nombre_centro", "") or f"Centro {code}",
        "titular": cen.get("titular", "") or "",
        "zona_mf": zona,
        "acs": cen.get("acs", "") or "",
        "region": cen.get("region", "") or "",
        "comuna": cen.get("comuna", "") or "",
        "tiene_ds": "si" if tiene_ds else "no",
        "biomasa_autorizada_t": "",
        "periodo_ds": "",
        "archivo_ds": "",
        "tiene_produccion_real": "si" if tiene_real else "no",
        "produccion_real_t": "",
        "produccion_autorizada_rca_t": "",
        "diferencia_t": "",
        "utilizacion_capacidad_pct": "",
        "superacion_ton": "",
        "fuente_produccion_real": "",
        "estado_cobertura": "",
    }

    if tiene_ds:
        d = ds_best[code]
        fila["biomasa_autorizada_t"] = d["biomasa_teorica_t"] if d["biomasa_teorica_t"] is not None else ""
        fila["periodo_ds"] = d["periodo"]
        fila["archivo_ds"] = d["archivo"]

    if tiene_real:
        pr = produccion_real_by_center[code]
        fila["produccion_real_t"] = pr["produccion_real_t"]
        fila["produccion_autorizada_rca_t"] = pr["produccion_autorizada_rca_t"]
        fila["diferencia_t"] = pr["diferencia_t"]
        fila["utilizacion_capacidad_pct"] = pr["utilizacion_capacidad_pct"]
        fila["superacion_ton"] = pr["superacion_ton"]
        fila["fuente_produccion_real"] = pr["fuente_produccion_real"]

    # Estado de cobertura
    if tiene_ds and tiene_real:
        fila["estado_cobertura"] = "COMPLETO (DS + SNIFA)"
    elif tiene_ds and not tiene_real:
        fila["estado_cobertura"] = "PARCIAL (solo DS, falta SNIFA)"
    elif not tiene_ds and tiene_real:
        fila["estado_cobertura"] = "PARCIAL (solo SNIFA, falta DS)"
    else:
        fila["estado_cobertura"] = "INCOMPLETO (falta DS y SNIFA)"

    reporte.append(fila)

# Ordenar por zona, acs, codigo
reporte.sort(key=lambda r: (r["zona_mf"], r["acs"], r["codigo_centro"]))

# ============================================================
# 5. Escribir CSV maestro
# ============================================================
out_csv = os.path.join(OUT, "cobertura_maestra_centros_zona.csv")
fieldnames = [
    "codigo_centro", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna",
    "tiene_ds", "biomasa_autorizada_t", "periodo_ds", "archivo_ds",
    "tiene_produccion_real", "produccion_real_t", "produccion_autorizada_rca_t",
    "diferencia_t", "utilizacion_capacidad_pct", "superacion_ton",
    "fuente_produccion_real", "estado_cobertura",
]
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    for r in reporte:
        w.writerow(r)

print(f"\nReporte maestro guardado en: {out_csv}")
print(f"Total centros con zona_mf: {len(reporte)}")

# ============================================================
# 6. Estadísticas de cobertura
# ============================================================
total = len(reporte)
con_ds = sum(1 for r in reporte if r["tiene_ds"] == "si")
con_real = sum(1 for r in reporte if r["tiene_produccion_real"] == "si")
con_ambos = sum(1 for r in reporte if r["tiene_ds"] == "si" and r["tiene_produccion_real"] == "si")
solo_ds = sum(1 for r in reporte if r["tiene_ds"] == "si" and r["tiene_produccion_real"] == "no")
solo_real = sum(1 for r in reporte if r["tiene_ds"] == "no" and r["tiene_produccion_real"] == "si")
nada = sum(1 for r in reporte if r["tiene_ds"] == "no" and r["tiene_produccion_real"] == "no")

print(f"\n=== ESTADÍSTICAS DE COBERTURA ===")
print(f"  Total centros en zonas de macrofauna: {total}")
print(f"  Con DS (capacidad autorizada): {con_ds} ({con_ds/total*100:.1f}%)")
print(f"  Con producción real (SNIFA): {con_real} ({con_real/total*100:.1f}%)")
print(f"  Con AMBOS (comparable): {con_ambos} ({con_ambos/total*100:.1f}%)")
print(f"  Solo DS (falta SNIFA): {solo_ds}")
print(f"  Solo SNIFA (falta DS): {solo_real}")
print(f"  Sin nada (falta ambos): {nada}")

# Por zona
print(f"\n=== COBERTURA POR ZONA ===")
zonas = defaultdict(lambda: {"total": 0, "con_ds": 0, "con_real": 0, "con_ambos": 0, "nada": 0})
for r in reporte:
    z = r["zona_mf"]
    zonas[z]["total"] += 1
    if r["tiene_ds"] == "si":
        zonas[z]["con_ds"] += 1
    if r["tiene_produccion_real"] == "si":
        zonas[z]["con_real"] += 1
    if r["tiene_ds"] == "si" and r["tiene_produccion_real"] == "si":
        zonas[z]["con_ambos"] += 1
    if r["tiene_ds"] == "no" and r["tiene_produccion_real"] == "no":
        zonas[z]["nada"] += 1

print(f"  {'Zona':<20} {'Total':>6} {'DS':>5} {'SNIFA':>6} {'Ambos':>6} {'Nada':>5} {'% Ambos':>8}")
for z in sorted(zonas.keys(), key=lambda x: -zonas[x]["total"]):
    d = zonas[z]
    pct = d["con_ambos"] / d["total"] * 100 if d["total"] else 0
    print(f"  {z:<20} {d['total']:>6} {d['con_ds']:>5} {d['con_real']:>6} {d['con_ambos']:>6} {d['nada']:>5} {pct:>7.1f}%")

# ============================================================
# 7. Reporte markdown
# ============================================================
lineas = []
lineas.append("# Reporte Maestro: Cobertura de Centros en Zonas de Macrofauna")
lineas.append("")
lineas.append("**Producción real (SNIFA) vs Producción máxima autorizada (DS)**")
lineas.append("")
lineas.append("**Fecha:** 2026-12-20")
lineas.append("**Proyecto:** IFOP Seguimiento CTD / objetivo_4")
lineas.append("")

lineas.append("## 1. Resumen ejecutivo")
lineas.append("")
lineas.append(f"- Total de centros dentro de zonas de macrofauna: **{total}**")
lineas.append(f"- Centros con capacidad autorizada (DS): **{con_ds}** ({con_ds/total*100:.1f}%)")
lineas.append(f"- Centros con producción real (SNIFA): **{con_real}** ({con_real/total*100:.1f}%)")
lineas.append(f"- Centros con AMBOS datos (comparable directamente): **{con_ambos}** ({con_ambos/total*100:.1f}%)")
lineas.append(f"- Centros con solo DS (falta producción real): **{solo_ds}**")
lineas.append(f"- Centros con solo producción real (falta DS): **{solo_real}**")
lineas.append(f"- Centros sin ningún dato (falta ambos): **{nada}**")
lineas.append("")

lineas.append("## 2. Cobertura por zona")
lineas.append("")
lineas.append("| zona_mf | total | con_DS | con_SNIFA | ambos | nada | %_ambos |")
lineas.append("|---|---:|---:|---:|---:|---:|---:|")
for z in sorted(zonas.keys(), key=lambda x: -zonas[x]["total"]):
    d = zonas[z]
    pct = d["con_ambos"] / d["total"] * 100 if d["total"] else 0
    lineas.append(f"| {z} | {d['total']} | {d['con_ds']} | {d['con_real']} | {d['con_ambos']} | {d['nada']} | {pct:.1f}% |")
lineas.append("")

lineas.append("## 3. Qué se necesita para completar el cuadro")
lineas.append("")
lineas.append("### A. Capacidad autorizada (DS) para los centros que no la tienen")
lineas.append(f"- {nada - solo_real} centros no tienen DS ni producción real.")
lineas.append(f"- {solo_ds} centros tienen DS pero no producción real.")
lineas.append("- La capacidad autorizada por centro en toneladas solo está disponible vía RCA (SNIFA), no en los IT_DAC de densidades (esos solo tienen peces a sembrar).")
lineas.append("")
lineas.append("### B. Producción real (SNIFA) para los centros que no la tienen")
lineas.append(f"- {solo_ds + nada} centros no tienen producción real de SNIFA.")
lineas.append("- Se requiere consultar SNIFA centro por centro (endpoint UnidadFiscalizable) o descargar más PDFs de fiscalización.")
lineas.append("")
lineas.append("## 4. Archivo de salida")
lineas.append("")
lineas.append("- `salidas/verificacion/snifa/cobertura_maestra_centros_zona.csv` — listado completo de centros en zonas de macrofauna con estado de cobertura.")
lineas.append("")

lineas.append("## 5. Próximos pasos")
lineas.append("")
lineas.append("1. La otra IA (SMITH) está explorando SNIFA vía `/UnidadFiscalizable` para obtener producción autorizada por centro en toneladas.")
lineas.append("2. Cuando tenga esos datos, se integran al cruce maestro por `codigo_centro` (= RNA).")
lineas.append("3. También se necesita persistencia del listado oficial de concesiones SUBPESCA (ya identificado: 1.283 de 1.292 códigos coinciden).")
lineas.append("4. Una vez completados ambos lados, se regenera el reporte final y se compila el informe Typst.")
lineas.append("")

report_path = os.path.join(OUT, "REPORTE_COBERTURA_MAESTRA.md")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lineas))

print(f"\nReporte markdown guardado en: {report_path}")
print("\n=== PROCESO COMPLETADO ===")
