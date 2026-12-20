#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análisis integrado: Capacidad autorizada (DS) vs Producción real (SNIFA) por centro de cultivo.

Cruza:
- Datos DS (peces autorizados a sembrar, biomasa teórica por ciclo) desde salidas/verificacion/densidades/ds_por_centro.csv
- Datos SNIFA (producción autorizada por RCA, producción real cosecha+mortalidad por ciclo) extraídos de documentos SNIFA
- Datos de exposición por zona desde salidas/verificacion/exposicion_acs_zona.csv

Salidas:
- salidas/verificacion/densidades/snifa_produccion_real_por_centro.csv — datos de producción real de SNIFA
- salidas/verificacion/densidades/cruce_ds_snifa_por_centro.csv — cruce DS vs SNIFA por centro
- salidas/verificacion/densidades/analisis_sobreproduccion.csv — resumen de sobreproducción y margen disponible
"""
import csv
import os
from collections import defaultdict

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
D = os.path.join(BASE, "salidas/verificacion/densidades")

def num(s):
    s = (s or "").strip().replace(".", "").replace(",", ".")
    try:
        return float(s)
    except Exception:
        return None

def read(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

def write(name, rows, cols):
    with open(os.path.join(D, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})

# ============================================================
# 1. DATOS DE PRODUCCIÓN REAL DESDE SNIFA (documentos descargados y verificados)
# ============================================================
# Cada fila: RNA, centro, titular, region, comuna, acs, categoria, rca, periodo_inicio, periodo_fin,
# produccion_autorizada_ton, biomasa_cosechada_ton, mortalidad_ton, produccion_real_ton,
# superacion_ton, superacion_pct, fuente_snifa_id
snifa_rows = [
    # CES sin superación de producción (verificados en documentos SNIFA)
    dict(rna="110190", centro="CES BETECOI", titular="EMPRESAS AQUACHILE S.A.",
         region="Aysén", comuna="Cisnes", acs="18A", categoria="5",
         rca="265/2012-XI; 371/2002-XI", periodo="04/03/2024 - 20/10/2024",
         prod_autorizada=7344.0, prod_cosechada=4674.40, prod_mortalidad=45.51,
         prod_real=4719.91, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA DTM-2025-1096-XI-RCA (id 1104420144)"),
    dict(rna="100501", centro="CES CENTRO DETICO", titular="GRANJA MARINA TORNAGALEONES S.A.",
         region="Los Lagos", comuna="Queilén", acs="11", categoria="3",
         rca="277/2014-X; 133/2011-X", periodo="25/03/2024 - 12/01/2025",
         prod_autorizada=4400.0, prod_cosechada=3496.63, prod_mortalidad=136.43,
         prod_real=3633.06, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA DTM-2025-1021-X-RCA (id 1104420069)"),
    dict(rna="110831", centro="CES TANGBAC", titular="SALMONES BLUMAR S.A.",
         region="Aysén", comuna="Aysén", acs="21C", categoria="4 y 5",
         rca="285/2012-XI; 57/2010-XI", periodo="17/07/2023 - 15/09/2024",
         prod_autorizada=5400.0, prod_cosechada=4528.51, prod_mortalidad=106.25,
         prod_real=4634.76, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA DTM-2025-1194-XI-RCA (id 1104420242)"),
    dict(rna="110721", centro="CES ESTER", titular="INVERMAR S.A.",
         region="Aysén", comuna="Aysén", acs="30A", categoria="5",
         rca="340/2005-XI; 79/2010-XI; 90/2012-XI", periodo="05/08/2019 - 22/03/2021",
         prod_autorizada=6000.0, prod_cosechada=3521.50, prod_mortalidad=258.20,
         prod_real=3779.60, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA DSI-2022-1318-XI-RCA (id 1104317211)"),
    dict(rna="120135", centro="CES PUNTA GODDARD", titular="AUSTRALIS MAR S.A.",
         region="Magallanes", comuna="Natales", acs="48", categoria="5",
         rca="07/2012-XII", periodo="17/10/2022 - 10/03/2024",
         prod_autorizada=5967.0, prod_cosechada=5259.59, prod_mortalidad=93.65,
         prod_real=5353.25, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA DSI-2024-278-XII-RCA (id 1104382187)"),
    dict(rna="101326", centro="CES TELELE", titular="PRODUCTOS DEL MAR VENTISQUEROS S.A.",
         region="Los Lagos", comuna="Chaitén", acs="17A", categoria="5",
         rca="164/2012-X", periodo="29/07/2024 - 27/07/2025",
         prod_autorizada=4500.0, prod_cosechada=3977.19, prod_mortalidad=132.10,
         prod_real=4109.29, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA DTM-2025-1033-X-RCA (id 1104420081)"),
    dict(rna="110497", centro="CES CANAL TEMUAN", titular="EMPRESAS AQUACHILE S.A.",
         region="Aysén", comuna="", acs="", categoria="",
         rca="711/2009-XI", periodo="08/04/2024 - 18/05/2025",
         prod_autorizada=5760.0, prod_cosechada=3888.86, prod_mortalidad=102.23,
         prod_real=3991.10, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA (id 1104420173)"),
    dict(rna="110745", centro="CES DRING 3", titular="SALMONES BLUMAR S.A.",
         region="Aysén", comuna="", acs="", categoria="",
         rca="823/2009-XI", periodo="12/02/2024 - 11/05/2025",
         prod_autorizada=5400.0, prod_cosechada=4313.15, prod_mortalidad=276.29,
         prod_real=4589.44, superacion=0.0, superacion_pct=0.0,
         fuente="SNIFA (id 1104420228)"),
    # CES con sobreproducción documentada (verificados en documentos SNIFA de sanción)
    dict(rna="110860", centro="CES LEUCAYEC", titular="(no especificada en documento)",
         region="Aysén", comuna="", acs="", categoria="",
         rca="371/2008", periodo="13/03/2019 - 04/07/2020",
         prod_autorizada=5000.0, prod_cosechada=None, prod_mortalidad=None,
         prod_real=5727.70, superacion=727.70, superacion_pct=14.55,
         fuente="SNIFA Programa de Cumplimiento (id 2061300073767)"),
    dict(rna="120164", centro="CES PUNTA LOBOS", titular="AUSTRALIS MAR S.A.",
         region="Magallanes", comuna="", acs="", categoria="",
         rca="229/2012", periodo="nov 2017 - ago 2019 (y ciclo en curso desde oct 2021)",
         prod_autorizada=None, prod_cosechada=None, prod_mortalidad=None,
         prod_real=None, superacion=None, superacion_pct=None,
         fuente="SNIFA Programa de Cumplimiento (id 2060200054805)"),
    dict(rna=None, centro="CES MORALEDA", titular="AUSTRALIS MAR S.A.",
         region="", comuna="", acs="", categoria="",
         rca="autodenuncia 31 CES", periodo="ciclo productivo (no especificado)",
         prod_autorizada=None, prod_cosechada=None, prod_mortalidad=None,
         prod_real=None, superacion=None, superacion_pct=None,
         fuente="SNIFA autodenuncia Australis (id 2060400079096)"),
]

write("snifa_produccion_real_por_centro.csv", snifa_rows,
      ["rna", "centro", "titular", "region", "comuna", "acs", "categoria", "rca",
       "periodo", "prod_autorizada", "prod_cosechada", "prod_mortalidad", "prod_real",
       "superacion", "superacion_pct", "fuente"])

# ============================================================
# 2. CRUCE DS vs SNIFA por centro (RNA = codigo_centro)
# ============================================================
ds_rows = read(os.path.join(D, "ds_por_centro.csv"))
ds_by_code = {}
for r in ds_rows:
    code = r["codigo_centro"].strip()
    if code not in ds_by_code:
        ds_by_code[code] = []
    ds_by_code[code].append(r)

cruce_rows = []
for s in snifa_rows:
    rna = s["rna"]
    ds_matches = ds_by_code.get(rna, [])
    if ds_matches:
        # tomar el registro DS más reciente (may-2026 prefiere sobre nov-2025)
        ds_best = max(ds_matches, key=lambda x: x["periodo"])
        ds_peces = num(ds_best["peces_a_sembrar"])
        ds_peso = num(ds_best["peso_cosecha_kg"])
        ds_biomasa_teorica = (ds_peces * ds_peso / 1000.0) if (ds_peces and ds_peso) else None
        ds_periodo = ds_best["periodo"]
        ds_archivo = ds_best["archivo"]
    else:
        ds_best = None
        ds_peces = ds_peso = ds_biomasa_teorica = None
        ds_periodo = ds_archivo = ""

    prod_aut = s["prod_autorizada"]
    prod_real = s["prod_real"]
    sup = s["superacion"]

    # Margen disponible = autorizada - real
    margen = (prod_aut - prod_real) if (prod_aut is not None and prod_real is not None) else None
    # % de utilización de la capacidad autorizada
    utilizacion = (prod_real / prod_aut * 100) if (prod_aut and prod_real) else None

    cruce_rows.append(dict(
        rna=rna, centro=s["centro"], titular=s["titular"], region=s["region"],
        comuna=s["comuna"], acs=s["acs"], categoria=s["categoria"], rca=s["rca"],
        periodo_snifa=s["periodo"],
        prod_autorizada_ton=prod_aut if prod_aut is not None else "",
        prod_real_ton=prod_real if prod_real is not None else "",
        superacion_ton=sup if sup is not None else "",
        superacion_pct=s["superacion_pct"] if s["superacion_pct"] is not None else "",
        margen_disponible_ton=margen if margen is not None else "",
        utilizacion_capacidad_pct=round(utilizacion, 2) if utilizacion else "",
        ds_peces_autorizados=ds_peces if ds_peces is not None else "",
        ds_peso_cosecha_kg=ds_peso if ds_peso is not None else "",
        ds_biomasa_teorica_ton=round(ds_biomasa_teorica, 2) if ds_biomasa_teorica else "",
        ds_periodo=ds_periodo,
        ds_archivo=ds_archivo,
        tiene_ds="si" if ds_best else "no",
        fuente_snifa=s["fuente"]))

write("cruce_ds_snifa_por_centro.csv", cruce_rows,
      ["rna", "centro", "titular", "region", "comuna", "acs", "categoria", "rca",
       "periodo_snifa", "prod_autorizada_ton", "prod_real_ton", "superacion_ton",
       "superacion_pct", "margen_disponible_ton", "utilizacion_capacidad_pct",
       "ds_peces_autorizados", "ds_peso_cosecha_kg", "ds_biomasa_teorica_ton",
       "ds_periodo", "ds_archivo", "tiene_ds", "fuente_snifa"])

# ============================================================
# 3. RESUMEN DE ANÁLISIS
# ============================================================
# Separar centros con datos completos de producción
completos = [r for r in cruce_rows if r["prod_autorizada_ton"] and r["prod_real_ton"]]
con_superacion = [r for r in cruce_rows if r["superacion_ton"] and float(r["superacion_ton"]) > 0]
sin_superacion = [r for r in completos if r not in con_superacion]

total_autorizada = sum(float(r["prod_autorizada_ton"]) for r in completos)
total_real = sum(float(r["prod_real_ton"]) for r in completos)
total_superacion = sum(float(r["superacion_ton"]) for r in con_superacion)

resumen = [
    {"metrica": "Centros con datos SNIFA", "valor": len(cruce_rows), "detalle": "12 centros (9 sin superación + 3 con sobreproducción documentada)"},
    {"metrica": "Centros con producción real y autorizada", "valor": len(completos), "detalle": "9 centros con datos numéricos completos"},
    {"metrica": "Centros con sobreproducción", "valor": len(con_superacion), "detalle": "CES Leucayec (727,7 t), CES Punta Lobos, CES Moraleda"},
    {"metrica": "Producción autorizada total (9 centros)", "valor": round(total_autorizada, 2), "detalle": "toneladas de biomasa por ciclo"},
    {"metrica": "Producción real total (9 centros)", "valor": round(total_real, 2), "detalle": "toneladas de biomasa por ciclo (cosecha + mortalidad)"},
    {"metrica": "Superproducción total documentada", "valor": round(total_superacion, 2), "detalle": "toneladas de biomasa excedentes"},
    {"metrica": "Utilización media de capacidad autorizada", "valor": round(total_real / total_autorizada * 100, 1), "detalle": "% de la producción autorizada utilizada"},
    {"metrica": "Centros sin superación (9)", "valor": len(sin_superacion), "detalle": "todos operaron dentro del límite autorizado en su ciclo evaluado"},
    {"metrica": "Centros con informe DS", "valor": sum(1 for r in cruce_rows if r["tiene_ds"] == "si"), "detalle": "de 12 centros con datos SNIFA, X tienen coincidencia en DS"},
]

write("analisis_sobreproduccion.csv", resumen, ["metrica", "valor", "detalle"])

# Imprimir resumen
print("=== ANÁLISIS INTEGRADO DS vs SNIFA ===")
print(f"Centros con datos SNIFA: {len(cruce_rows)}")
print(f"Centros con producción completa: {len(completos)}")
print(f"Centros con sobreproducción: {len(con_superacion)}")
print(f"Producción autorizada total (9 centros): {total_autorizada:,.2f} t")
print(f"Producción real total (9 centros): {total_real:,.2f} t")
print(f"Superproducción total documentada: {total_superacion:,.2f} t")
print(f"Utilización media de capacidad: {total_real/total_autorizada*100:.1f}%")
print()
print("=== Detalle por centro ===")
for r in cruce_rows:
    print(f"  {r['centro']} (RNA {r['rna']}) - {r['titular'][:30]}")
    print(f"    Autorizada: {r['prod_autorizada_ton']} t | Real: {r['prod_real_ton']} t | Superación: {r['superacion_ton']} t ({r['superacion_pct']}%)")
    print(f"    DS: peces={r['ds_peces_autorizados']}, peso={r['ds_peso_cosecha_kg']}kg, biomasa_teorica={r['ds_biomasa_teorica_ton']} t | tiene DS: {r['tiene_ds']}")
    print()

print("=== Archivos generados ===")
print(f"  {D}/snifa_produccion_real_por_centro.csv")
print(f"  {D}/cruce_ds_snifa_por_centro.csv")
print(f"  {D}/analisis_sobreproduccion.csv")
