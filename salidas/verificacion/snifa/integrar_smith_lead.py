#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera el archivo de integración SMITH -> lead según lo acordado en
COORDINACION_AGENTES.md (sección "Punto de integración"): CSV separado, sin
sobrescribir capacidad_productiva_centros.csv ni cruce_maestro_real_vs_autorizado.csv.

Entrada:  salidas/verificacion/snifa/produccion_ciclos_snifa.csv
          (30 informes de fiscalización SNIFA con tabla de ciclos, extraídos
           de pdfs_secuenciales/ por explorar_snifa_unidades.py)
Salida:   salidas/verificacion/snifa/integracion_smith_a_lead.csv
          Una fila por centro x ciclo, con producción autorizada (RCA/proyecto
          técnico), producción real (cosecha + mortalidad, art. 2 letra n
          D.S. 320/2001) y superación. El lead hace el join por codigo_centro.

Uso: ~/miniconda3/envs/r_env/bin/python integrar_smith_lead.py
"""
import csv
import os
import re
import subprocess

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
SN = os.path.join(BASE, "salidas/verificacion/snifa")
PDF_DIR = os.path.join(SN, "pdfs_secuenciales")

# patrones para el número de RCA citado en el informe
pat_rca_num = re.compile(r"RCA\s+(\d{1,4}/\d{4}-[A-ZIVX]+(?:\s*\(\w+\))?)")
pat_aut = re.compile(r"producci[oó]n autorizada para el CES es de\s*([\d.,]+)\s*toneladas", re.I)
pat_rna = re.compile(r"RNA\s*(\d+)")
pat_nombre = re.compile(r"CES\s+([A-ZÁÉÍÓÚÜÑ0-9\s]+?)\s*\(RNA")
pat_fecha = re.compile(r"\d{2}/\d{2}/\d{4}")
pat_num = re.compile(r"^\s*[\d.,]+\s+[\d.,]+\s+[\d.,]+\s+[\d.,]+\s+[\d.,]+\s+[\d.,]+\s*$")


def num(s):
    return float(s.replace(".", "").replace(",", "."))


def maestro_zonas():
    z = {}
    with open(os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv"),
              encoding="utf-8") as f:
        for r in csv.DictReader(f):
            z[r["codigo_centro"].strip()] = (r.get("zona_mf", ""), r.get("titular", ""))
    return z


def main():
    zonas = maestro_zonas()
    filas = []
    for p in sorted(os.listdir(PDF_DIR)):
        if not p.endswith(".pdf"):
            continue
        path = os.path.join(PDF_DIR, p)
        try:
            t = subprocess.run(["pdftotext", "-layout", path, "-"],
                               capture_output=True, text=True, timeout=30).stdout
        except Exception:
            continue
        if len(t.strip()) < 200:
            continue
        m_aut = pat_aut.search(t)
        if not m_aut:
            continue
        m_rna = pat_rna.search(t)
        m_nom = pat_nombre.search(t)
        m_rca = pat_rca_num.search(t)
        rna = m_rna.group(1) if m_rna else ""
        nombre = m_nom.group(1).strip() if m_nom else ""
        prod_aut = num(m_aut.group(1))
        rca_num = m_rca.group(1).strip() if m_rca else ""
        zona, titular = zonas.get(rna, ("", ""))

        lineas = t.split("\n")
        fechas, nums = [], []
        for ln in lineas:
            if pat_num.match(ln):
                partes = ln.split()
                if len(partes) == 6:
                    nums.append(partes)
            f = pat_fecha.findall(ln)
            if f:
                fechas.extend(f)
        n = min(len(nums), len(fechas) // 2)
        if n == 0:
            filas.append({
                "codigo_centro": rna, "nombre_centro": nombre, "zona_mf": zona,
                "titular": titular, "produccion_autorizada_rca_t": prod_aut,
                "ciclo_inicio": "", "ciclo_fin": "", "limite_autorizado_t": "",
                "biomasa_cosechada_t": "", "mortalidad_t": "",
                "produccion_biomasa_t": "", "superacion_t": "", "superacion_pct": "",
                "rca_instrumento": rca_num, "fuente_rca": f"SNIFA {p}",
            })
            continue
        for i in range(n):
            ini, fin = fechas[2 * i], fechas[2 * i + 1]
            lim, cosecha, mort, prod, sup_t, sup_p = [num(x) for x in nums[i]]
            filas.append({
                "codigo_centro": rna, "nombre_centro": nombre, "zona_mf": zona,
                "titular": titular, "produccion_autorizada_rca_t": prod_aut,
                "ciclo_inicio": ini, "ciclo_fin": fin, "limite_autorizado_t": lim,
                "biomasa_cosechada_t": cosecha, "mortalidad_t": mort,
                "produccion_biomasa_t": prod, "superacion_t": sup_t,
                "superacion_pct": sup_p, "rca_instrumento": rca_num,
                "fuente_rca": f"SNIFA {p}",
            })

    out = os.path.join(SN, "integracion_smith_a_lead.csv")
    campos = ["codigo_centro", "nombre_centro", "zona_mf", "titular",
              "produccion_autorizada_rca_t", "ciclo_inicio", "ciclo_fin",
              "limite_autorizado_t", "biomasa_cosechada_t", "mortalidad_t",
              "produccion_biomasa_t", "superacion_t", "superacion_pct",
              "rca_instrumento", "fuente_rca"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
    rnas = sorted({r["codigo_centro"] for r in filas})
    print(f"Filas: {len(filas)} | centros únicos: {len(rnas)}")
    print(f"Guardado: {out}")


if __name__ == "__main__":
    main()