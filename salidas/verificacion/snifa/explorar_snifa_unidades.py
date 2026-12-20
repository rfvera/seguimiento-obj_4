#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Descarga el Catastro de Unidades Fiscalizables de SNIFA (un solo POST) y
cruza los RNA del catastro con la tabla maestra de centros.

Hallazgo clave (20-dic-2026): el endpoint
POST https://snifa.sma.gob.cl/UnidadFiscalizable/Resultado  con campo "nombre"
devuelve el catastro completo (HTML, ~3,4 MB) con columnas:
#, Unidad Fiscalizable, Nombre Razon Social, Region, Categoria, Comuna, Detalle.
El nombre de la unidad incluye el RNA entre paréntesis, p. ej.
"CES MARTITA (RNA 110759)", y "Ver detalles" enlaza a
/UnidadFiscalizable/Ficha/{id}. Esto permite mapear códigos de centro
(nuestros 1.292) a fichas SNIFA sin búsqueda por nombre.

Salidas:
- salidas/verificacion/snifa/catastro_snifa.csv        (catastro completo)
- salidas/verificacion/snifa/cruce_centros_snifa.csv   (maestro x catastro)
- salidas/verificacion/snifa/log_exploracion_snifa.txt (log)

Uso: ~/miniconda3/envs/r_env/bin/python explorar_snifa_unidades.py
"""
import csv
import html
import os
import re
import sys
import time
import urllib.request

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
OUT = os.path.join(BASE, "salidas/verificacion/snifa")
URL = "https://snifa.sma.gob.cl/UnidadFiscalizable/Resultado"
UA = "Mozilla/5.0 (X11; Linux x86_64) IFOP-objetivo4/1.0"


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    with open(os.path.join(OUT, "log_exploracion_snifa.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def descargar_catastro(nombre=""):
    data = f"nombre={nombre}".encode()
    req = urllib.request.Request(URL, data=data, headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Requested-With": "XMLHttpRequest",
        "User-Agent": UA,
    })
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read().decode("utf-8", errors="replace")


def limpiar(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def parsear_catastro(html_text):
    m = re.search(r"<tbody[^>]*>(.*?)</tbody>", html_text, re.S)
    if not m:
        return []
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(cells) < 7:
            continue
        ficha = re.search(r"/UnidadFiscalizable/Ficha/(\d+)", tr)
        nombre_uf = limpiar(cells[1])
        rna = ""
        m_rna = re.search(r"\(RNA\s*(\d+)\)", nombre_uf)
        if m_rna:
            rna = m_rna.group(1)
        rows.append({
            "ficha_id": ficha.group(1) if ficha else "",
            "unidad_fiscalizable": nombre_uf,
            "rna": rna,
            "razon_social": limpiar(cells[2]),
            "region": limpiar(cells[3]),
            "categoria": limpiar(cells[4]),
            "comuna": limpiar(cells[5]),
        })
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    log("Descargando catastro SNIFA (POST /UnidadFiscalizable/Resultado, nombre vacío)...")
    t = descargar_catastro("")
    log(f"HTML recibido: {len(t)} bytes")
    filas = parsear_catastro(t)
    log(f"Unidades parseadas: {len(filas)}")
    if len(filas) < 100:
        log("ERROR: parseo insuficiente; abortando sin sobrescribir.")
        sys.exit(1)

    # guardar HTML crudo para trazabilidad
    with open(os.path.join(OUT, "catastro_snifa.html"), "w", encoding="utf-8") as f:
        f.write(t)

    # CSV catastro completo
    path_cat = os.path.join(OUT, "catastro_snifa.csv")
    campos = ["ficha_id", "unidad_fiscalizable", "rna", "razon_social",
              "region", "categoria", "comuna"]
    with open(path_cat, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
    log(f"Catastro guardado: {path_cat} ({len(filas)} filas)")

    pes = [r for r in filas if r["categoria"] == "Pesca y Acuicultura"]
    con_rna = [r for r in filas if r["rna"]]
    log(f"Categoría Pesca y Acuicultura: {len(pes)}; con RNA: {len(con_rna)}")

    # cruce con maestro de centros
    path_maestro = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
    maestro = {}
    with open(path_maestro, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            maestro[r["codigo_centro"].strip()] = r

    por_rna = {}
    for r in filas:
        if r["rna"]:
            por_rna.setdefault(r["rna"], []).append(r)

    path_cruce = os.path.join(OUT, "cruce_centros_snifa.csv")
    campos_cruce = ["codigo_centro", "nombre_centro", "titular", "zona_mf", "acs",
                    "comuna", "encontrado_en_snifa", "ficha_id", "rna_snifa",
                    "unidad_fiscalizable_snifa", "razon_social_snifa",
                    "region_snifa", "comuna_snifa", "categoria_snifa"]
    n_int = 0
    with open(path_cruce, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos_cruce)
        w.writeheader()
        for cod, c in maestro.items():
            hits = por_rna.get(cod, [])
            w.writerow({
                "codigo_centro": cod,
                "nombre_centro": c.get("nombre_centro", ""),
                "titular": c.get("titular", ""),
                "zona_mf": c.get("zona_mf", ""),
                "acs": c.get("acs", ""),
                "comuna": c.get("comuna", ""),
                "encontrado_en_snifa": "si" if hits else "no",
                "ficha_id": hits[0]["ficha_id"] if hits else "",
                "rna_snifa": cod if hits else "",
                "unidad_fiscalizable_snifa": hits[0]["unidad_fiscalizable"] if hits else "",
                "razon_social_snifa": hits[0]["razon_social"] if hits else "",
                "region_snifa": hits[0]["region"] if hits else "",
                "comuna_snifa": hits[0]["comuna"] if hits else "",
                "categoria_snifa": hits[0]["categoria"] if hits else "",
            })
            if hits:
                n_int += 1
    log(f"Cruce guardado: {path_cruce}")
    log(f"Centros del maestro con RNA presente en el catastro: {n_int} de {len(maestro)} "
        f"({n_int/len(maestro)*100:.1f}%)")


if __name__ == "__main__":
    main()