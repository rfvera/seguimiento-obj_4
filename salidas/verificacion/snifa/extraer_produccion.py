#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extrae de los PDFs SNIFA (Superintendencia del Medio Ambiente, Chile) los datos
de produccion autorizada vs produccion real por centro salmonero (CES).

Lee PDFs de:
  /home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa/pdfs_secuenciales/
Escribe CSV a:
  /home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa/produccion_real_extraida_pdfs.csv

Uso: python3 extraer_produccion.py
"""

import os
import re
import csv
import subprocess
import glob

PDF_DIR = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa/pdfs_secuenciales"
OUT_CSV = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa/produccion_real_extraida_pdfs.csv"

COLUMNS = [
    "archivo_pdf",
    "id_descarga",
    "rna",
    "nombre_centro",
    "titular",
    "comuna",
    "region",
    "rca",
    "acs",
    "periodo_analisis",
    "fecha_creacion_informe",
    "prod_autorizada_ton",
    "limite_autorizado_tabla",
    "biomasa_cosechada_ton",
    "mortalidad_total_ton",
    "produccion_real_ton",
    "superacion_ton",
    "superacion_pct",
    "hay_superacion",
    "estado_extraccion",
]


def to_float(s):
    """Convierte '4.800,00' -> 4800.0 ; '258,20' -> 258.2 ; '0,00' -> 0.0"""
    if s is None:
        return None
    s = s.strip()
    if s == "":
        return None
    # quitar puntos (miles), cambiar coma decimal por punto
    s = s.replace(".", "")
    s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def run_pdftotext(path):
    """Devuelve texto extraido con -layout o None si falla."""
    try:
        res = subprocess.run(
            ["pdftotext", "-layout", path, "-"],
            capture_output=True, text=True, timeout=120, encoding="utf-8",
        )
        if res.returncode != 0:
            return None
        txt = res.stdout
        if not txt or txt.strip() == "":
            return None
        return txt
    except Exception:
        return None


def extract_field(pattern, text, group=1, flags=re.IGNORECASE):
    m = re.search(pattern, text, flags)
    if m:
        return m.group(group).strip()
    return None


def extract_all(pattern, text, flags=re.IGNORECASE):
    return [m.strip() for m in re.findall(pattern, text, flags)]


def clean_periodo(s):
    if s is None:
        return None
    s = s.strip()
    # quitar numeros de ciclo tipo "(1) ", "(2) " al inicio
    s = re.sub(r"^\(\d+\)\s*,\s*", "", s)
    s = re.sub(r"^\(\d+\)\s+", "", s)
    return s


def parse_pdf(path):
    filename = os.path.basename(path)
    # id_descarga desde nombre: snifa_1104420247.pdf -> 1104420247
    m_id = re.search(r"snifa_(\d+)\.pdf$", filename)
    id_descarga = m_id.group(1) if m_id else None

    text = run_pdftotext(path)
    if text is None:
        return {
            "archivo_pdf": filename, "id_descarga": id_descarga,
            "rna": None, "nombre_centro": None, "titular": None,
            "comuna": None, "region": None, "rca": None, "acs": None,
            "periodo_analisis": None, "fecha_creacion_informe": None,
            "prod_autorizada_ton": None, "limite_autorizado_tabla": None,
            "biomasa_cosechada_ton": None, "mortalidad_total_ton": None,
            "produccion_real_ton": None, "superacion_ton": None,
            "superacion_pct": None, "hay_superacion": "no",
            "estado_extraccion": "error_pdf",
        }

    row = {
        "archivo_pdf": filename,
        "id_descarga": id_descarga,
    }

    # ---- RNA ----
    # cabecera: "CES NOMBRE (RNA 110783)"  o  "CES ESTER (RNA 110721)"
    rna = extract_field(r"RNA\s*(\d{5,})", text)
    if rna is None:
        rna = extract_field(r"Registro Nacional de Acuicultura\s*\(RNA\):\s*(\d+)", text)
    row["rna"] = rna

    # ---- nombre centro ----
    nombre = extract_field(r"CES\s+(.+?)\s*\(RNA\s*\d+\)", text)
    if nombre is None:
        nombre = extract_field(r"Unidad Fiscalizable\s*\(UF\):\s*CES\s+(.+?)\s*\(RNA", text)
    if nombre is None:
        nombre = extract_field(r"Unidad Fiscalizable\s*\(UF\):\s*(.+)", text)
    row["nombre_centro"] = nombre

    # ---- titular ----
    titular = extract_field(r"Titular:\s*(.+)", text)
    if titular is None:
        titular = extract_field(r"Nombre del Titular denunciado\s*(.+)", text)
    row["titular"] = titular

    # ---- comuna ----
    comuna = extract_field(r"Comuna:\s*(.+)", text)
    row["comuna"] = comuna

    # ---- region ----
    region = None
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if re.match(r"\s*Regi[oó]n:\s*$", ln, re.IGNORECASE):
            # valor partido entre linea anterior y linea siguiente
            prev = lines[i - 1].strip() if i - 1 >= 0 else ""
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            parts = [p for p in [prev, nxt] if p]
            region = " ".join(parts)
            break
    if region is None:
        m = re.search(r"Regi[oó]n:\s*([^\n]+)", text, re.IGNORECASE)
        if m:
            region = m.group(1).strip()
    row["region"] = region

    # ---- RCA resoluciones ----
    rcas = extract_all(r"\d{1,4}/\d{4}-[A-Z]{1,2}", text)
    # filtrar solo los que parecen RCA (anio >= 1900). Formato: NNNN/YYYY-ZZ
    rcas_filtrados = []
    for rc in rcas:
        try:
            anio = int(rc.split("/")[1].split("-")[0])
            if anio >= 1900:
                rcas_filtrados.append(rc)
        except ValueError:
            pass
    rcas = rcas_filtrados
    row["rca"] = "; ".join(dict.fromkeys(rcas)) if rcas else None

    # ---- ACS ----
    acs = extract_field(r"ACS\)\s*([A-Z0-9]+)", text)
    if acs is None:
        acs = extract_field(r"Agrupaci[oó]n de Concesiones de Salm[ií]dos\s*\(ACS\)\s*([A-Z0-9]+)", text)
    row["acs"] = acs

    # ---- periodo de analisis ----
    periodo = extract_field(r"Per.?odo de an.?lisis\s*(.+)", text)
    row["periodo_analisis"] = clean_periodo(periodo)

    # ---- fecha creacion informe ----
    fecha_cre = extract_field(r"Fecha creaci[oó]n:\s*(\d{2}[-/]\d{2}[-/]\d{4})", text)
    row["fecha_creacion_informe"] = fecha_cre

    # ---- produccion autorizada (texto) ----
    prod_aut = extract_field(r"producci[oó]n autorizada para el CES es de\s*([\d.]+(?:[.,]\d+)?)\s*toneladas", text)
    if prod_aut is None:
        prod_aut = extract_field(r"producci[oó]n autorizada.*?es de\s*([\d.]+(?:[.,]\d+)?)\s*toneladas", text)
    row["prod_autorizada_ton"] = to_float(prod_aut)

    # ---- TABLA DE PRODUCCION ----
    # region de la tabla: desde cabecera "Límite ... autorizado" hasta "Figura 2" o nota "*Produccion"
    tabla_estado = "sin_tabla"
    limite_tab = biomasa = mortalidad = produccion = sup_ton = sup_pct = None
    hay_sup = "no"

    # localizar bloque de tabla
    idx_limite = text.find("Límite")
    if idx_limite == -1:
        idx_limite = text.find("Limite")
    idx_figura = text.find("Figura 2")
    idx_nota = text.find("*Produccion")
    if idx_nota == -1:
        idx_nota = text.find("*  Produccion")

    end = len(text)
    if idx_figura != -1 and idx_figura > idx_limite:
        end = idx_figura
    if idx_nota != -1 and idx_nota > idx_limite and idx_nota < end:
        end = idx_nota

    tabla_block = text[idx_limite:end] if idx_limite != -1 else ""

    # patron de fila de datos: 6 campos numericos con formato miles.separadores
    # ej: "6.000,00   3.521,50   258,20   3.779,60   0,00   0,00"
    num = r"((?:\d{1,3}(?:\.\d{3})*|\d+),\d{2})"
    pat = (
        r"^\s*"
        + num + r"\s+"
        + num + r"\s+"
        + num + r"\s+"
        + num + r"\s+"
        + num + r"\s+"
        + num
        + r"\s*$"
    )
    data_line_re = re.compile(pat)

    filas = []
    for line in tabla_block.splitlines():
        m = data_line_re.match(line)
        if m:
            filas.append([to_float(g) for g in m.groups()])

    if filas:
        tabla_estado = "exito"
        # tomar la ULTIMA fila (ciclo mas reciente) como representante del PDF
        last = filas[-1]
        limite_tab, biomasa, mortalidad, produccion, sup_ton, sup_pct = last
        if sup_ton is not None and sup_ton > 0:
            hay_sup = "sí"

    row["limite_autorizado_tabla"] = limite_tab
    row["biomasa_cosechada_ton"] = biomasa
    row["mortalidad_total_ton"] = mortalidad
    row["produccion_real_ton"] = produccion
    row["superacion_ton"] = sup_ton
    row["superacion_pct"] = sup_pct

    # hay_superacion: si tabla indica superacion > 0 -> si ; si resumen dice
    # "no se detectaron hallazgos vinculados a la superación" -> no (salvo que tabla diga si)
    if hay_sup == "sí":
        row["hay_superacion"] = "sí"
    else:
        # verificar resumen
        if re.search(r"no se detectaron hallazgos vinculados a la superaci.?n", text, re.IGNORECASE):
            row["hay_superacion"] = "no"
        elif re.search(r"super.? la producci.?n m[aá]xima autorizada", text, re.IGNORECASE):
            row["hay_superacion"] = "sí"
        else:
            row["hay_superacion"] = "no"

    # estado final
    if tabla_estado == "error_pdf":
        row["estado_extraccion"] = "error_pdf"
    elif filas:
        row["estado_extraccion"] = "exito"
    else:
        row["estado_extraccion"] = "sin_tabla"

    return row


def main():
    pdfs = sorted(glob.glob(os.path.join(PDF_DIR, "*.pdf")))
    print(f"PDFs encontrados: {len(pdfs)}")

    rows = []
    for i, path in enumerate(pdfs, 1):
        row = parse_pdf(path)
        rows.append(row)
        if i % 20 == 0 or i == len(pdfs):
            print(f"  procesados {i}/{len(pdfs)} -> {row['archivo_pdf']} [{row['estado_extraccion']}]")

    # escribir CSV
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    # resumen
    total = len(rows)
    exito = sum(1 for r in rows if r["estado_extraccion"] == "exito")
    sin_tabla = sum(1 for r in rows if r["estado_extraccion"] == "sin_tabla")
    errores = sum(1 for r in rows if r["estado_extraccion"] == "error_pdf")
    parcial = sum(1 for r in rows if r["estado_extraccion"] == "parcial")
    con_tabla = exito  # exito implica tabla de produccion
    hay_sup_si = sum(1 for r in rows if r["hay_superacion"] == "sí")

    print("\n===== RESUMEN =====")
    print(f"Total PDFs: {total}")
    print(f"Exitosos (con tabla produccion): {exito}")
    print(f"Sin tabla de produccion: {sin_tabla}")
    print(f"Errores PDF: {errores}")
    print(f"Parciales: {parcial}")
    print(f"Con superacion (hay_superacion=sí): {hay_sup_si}")
    print(f"CSV escrito en: {OUT_CSV}")


if __name__ == "__main__":
    main()
