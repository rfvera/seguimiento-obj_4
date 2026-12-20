#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Descarga masiva de informes de producción máxima desde SNIFA.

Fase 1: Paginación completa del grid para obtener todos los centros de "Pesca y Acuicultura"
        con su ID de ficha en SNIFA.
Fase 2: Para cada centro, visitar su ficha individual (/UnidadFiscalizable/Ficha/{id})
        para encontrar enlaces de descarga de informes de producción máxima.
Fase 3: Descargar cada PDF de producción y extraer los datos (producción autorizada vs real).

Salidas:
- salidas/verificacion/snifa/centros_acuicultura.csv — listado completo de centros
- salidas/verificacion/snifa/log_progreso.csv — progreso de descarga por centro
- salidas/verificacion/snifa/produccion_extraida.csv — datos de producción extraídos
- salidas/verificacion/snifa/pdfs/ — PDFs descargados
"""
import csv
import json
import os
import re
import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://snifa.sma.gob.cl"
GRID_URL = f"{BASE_URL}/Fiscalizacion/ObtenerResultadosGrid"
DESCARGA_URL = f"{BASE_URL}/General/Descargar/"

OUT_DIR = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa"
PDF_DIR = os.path.join(OUT_DIR, "pdfs")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)

HEADERS = {
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
}

session = requests.Session()
session.headers.update(HEADERS)


def obtener_pagina(start, length=100):
    """Obtiene una página de resultados del grid de fiscalizaciones."""
    data = (
        f"draw=1&columns%5B0%5D%5Bdata%5D=0&columns%5B0%5D%5Bname%5D=&"
        f"columns%5B0%5D%5Bsearchable%5D=true&columns%5B0%5D%5Borderable%5D=false&"
        f"columns%5B0%5D%5Bsearch%5D%5Bvalue%5D=&columns%5B0%5D%5Bsearch%5D%5Bregex%5D=false&"
        f"columns%5B1%5D%5Bdata%5D=1&columns%5B1%5D%5Bname%5D=&columns%5B1%5D%5Bsearchable%5D=true&"
        f"columns%5B1%5D%5Borderable%5D=true&columns%5B1%5D%5Bsearch%5D%5Bvalue%5D=&"
        f"columns%5B1%5D%5Bsearch%5D%5Bregex%5D=false&order%5B0%5D%5Bcolumn%5D=0&"
        f"order%5B0%5D%5Bdir%5D=asc&start={start}&length={length}&"
        f"search%5Bvalue%5D=&search%5Bregex%5D=false&_={int(time.time()*1000)}"
    )
    resp = session.post(GRID_URL, data=data, timeout=60)
    resp.raise_for_status()
    return resp.json()


def limpiar_html(texto):
    if not texto:
        return ""
    soup = BeautifulSoup(texto, "html.parser")
    return soup.get_text(" ", strip=True)


def extraer_rna(texto):
    m = re.search(r"RNA\s*(\d+)", texto)
    return m.group(1) if m else ""


def fase1_obtener_centros():
    """Pagina todo el grid y filtra por Pesca y Acuicultura."""
    centros = []
    start = 0
    length = 100
    pagina = 0

    while True:
        pagina += 1
        try:
            d = obtener_pagina(start, length)
        except Exception as e:
            print(f"  Error página {pagina}: {e}, reintentando en 10s...")
            time.sleep(10)
            continue

        rows = d.get("data", [])
        if not rows:
            break

        for row in rows:
            categoria = limpiar_html(row[3])
            if "Pesca y Acuicultura" not in categoria:
                continue

            titular = limpiar_html(row[2])
            uf_html = row[4]
            uf_texto = limpiar_html(uf_html)
            rna = extraer_rna(uf_texto)
            nombre_centro = uf_texto.replace(f"(RNA {rna})", "").strip() if rna else uf_texto
            region = limpiar_html(row[5])
            comuna = limpiar_html(row[6])

            m_ficha = re.search(r"/UnidadFiscalizable/Ficha/(\d+)", uf_html)
            ficha_id = m_ficha.group(1) if m_ficha else ""

            centros.append({
                "rna": rna,
                "nombre_centro": nombre_centro,
                "titular": titular,
                "region": region,
                "comuna": comuna,
                "categoria": categoria,
                "ficha_id": ficha_id,
                "expediente": limpiar_html(row[1]),
            })

        total = d.get("recordsTotal", 0)
        print(f"Página {pagina}: start={start}, centros acuícolas acumulados: {len(centros)} (total registros SNIFA: {total})")

        if start + length >= total:
            break

        start += length
        time.sleep(0.3)

    # Deduplicar por RNA
    visto = set()
    centros_unicos = []
    for c in centros:
        if c["rna"] and c["rna"] not in visto:
            visto.add(c["rna"])
            centros_unicos.append(c)

    print(f"\n=== FASE 1 COMPLETADA ===")
    print(f"Centros de acuicultura únicos: {len(centros_unicos)}")

    # Guardar CSV
    csv_path = os.path.join(OUT_DIR, "centros_acuicultura.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["rna", "nombre_centro", "titular", "region", "comuna", "categoria", "ficha_id", "expediente"])
        w.writeheader()
        for c in centros_unicos:
            w.writerow(c)
    print(f"Guardado: {csv_path}")

    return centros_unicos


def fase2_visitar_fichas(centros, inicio_desde=0):
    """Para cada centro, visitar su ficha y buscar enlaces de descarga de producción."""
    log_path = os.path.join(OUT_DIR, "log_progreso.csv")
    prod_path = os.path.join(OUT_DIR, "produccion_extraida.csv")

    # Cargar progreso previo si existe
    procesados = set()
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                procesados.add(row["rna"])

    # Escribir cabecera si no existe
    if not os.path.exists(log_path):
        with open(log_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["rna", "nombre_centro", "titular", "region", "comuna", "ficha_id", "estado", "enlaces_encontrados", "pdfs_descargados"])
            w.writeheader()

    resultados = []

    for i, c in enumerate(centros[inicio_desde:], start=inicio_desde + 1):
        rna = c["rna"]
        if rna in procesados:
            continue

        nombre = c["nombre_centro"]
        ficha_id = c["ficha_id"]
        print(f"  [{i}/{len(centros)}] RNA {rna}: {nombre[:50]}", end=" ... ")

        estado = "error"
        enlaces = 0
        pdfs = 0

        if not ficha_id:
            print("SIN FICHA_ID")
            estado = "sin_ficha"
        else:
            try:
                ficha_url = f"{BASE_URL}/UnidadFiscalizable/Ficha/{ficha_id}"
                resp = session.get(ficha_url, timeout=30)
                if resp.status_code == 200:
                    html = resp.text
                    # Buscar enlaces de descarga de documentos
                    enlaces_descarga = re.findall(r'/General/Descargar/(\d+)', html)
                    # También buscar "informe técnico", "producción", "fiscalización"
                    enlaces_produccion = []
                    for eid in enlaces_descarga:
                        # Verificar si el contexto menciona producción
                        contexto = html[max(0, html.find(f'Descargar/{eid}') - 200):html.find(f'Descargar/{eid}') + 200]
                        if any(p in contexto.lower() for p in ["producción", "produccion", "técnico", "fiscalización", "informe"]):
                            enlaces_produccion.append(eid)
                    
                    enlaces = len(enlaces_descarga)
                    pdfs = len(enlaces_produccion)
                    
                    if enlaces_produccion:
                        estado = "enlaces_encontrados"
                        print(f"{enlaces_produccion} enlaces de producción")
                    else:
                        estado = "sin_produccion"
                        print(f"{enlaces} enlaces (ninguno de producción)")
                    
                    # Guardar los IDs de descarga encontrados para posterior descarga
                    for eid in enlaces_produccion:
                        resultados.append({
                            "rna": rna,
                            "nombre_centro": nombre,
                            "titular": c["titular"],
                            "region": c["region"],
                            "comuna": c["comuna"],
                            "ficha_id": ficha_id,
                            "id_descarga": eid,
                            "centro_en_ficha": nombre,
                        })
                else:
                    print(f"HTTP {resp.status_code}")
                    estado = f"http_{resp.status_code}"
            except Exception as e:
                print(f"EXCEPCIÓN: {e}")
                estado = "excepcion"

        # Guardar log incrementalmente
        with open(log_path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["rna", "nombre_centro", "titular", "region", "comuna", "ficha_id", "estado", "enlaces_encontrados", "pdfs_descargados"])
            w.writerow({
                "rna": rna, "nombre_centro": nombre, "titular": c["titular"],
                "region": c["region"], "comuna": c["comuna"], "ficha_id": ficha_id,
                "estado": estado, "enlaces_encontrados": enlaces, "pdfs_descargados": pdfs
            })

        time.sleep(0.5)  # Rate limiting

    # Guardar resultados de enlaces encontrados
    enlaces_path = os.path.join(OUT_DIR, "enlaces_produccion.csv")
    with open(enlaces_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["rna", "nombre_centro", "titular", "region", "comuna", "ficha_id", "id_descarga"])
        w.writeheader()
        for r in resultados:
            w.writerow(r)
    print(f"\n=== FASE 2 COMPLETADA ===")
    print(f"Enlaces de producción encontrados: {len(resultados)}")
    print(f"Guardado: {enlaces_path}")

    return resultados


def fase3_descargar_pdfs(enlaces):
    """Descarga los PDFs de producción encontrados."""
    csv_prod = os.path.join(OUT_DIR, "produccion_extraida.csv")
    
    # Cargar progreso previo
    ya_procesados = set()
    if os.path.exists(csv_prod):
        with open(csv_prod, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                ya_procesados.add(row["id_descarga"])

    if not os.path.exists(csv_prod):
        with open(csv_prod, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["rna", "nombre_centro", "titular", "region", "comuna", "id_descarga", "prod_autorizada_ton", "prod_real_ton", "superacion_ton", "superacion_pct", "periodo", "estado"])
            w.writeheader()

    for i, e in enumerate(enlaces):
        id_desc = e["id_descarga"]
        if id_desc in ya_procesados:
            continue

        print(f"  [{i+1}/{len(enlaces)}] Descargando ID {id_desc}: {e['nombre_centro'][:40]}", end=" ... ")
        
        try:
            resp = session.get(f"{DESCARGA_URL}{id_desc}", timeout=60)
            if resp.status_code == 200 and "application/pdf" in resp.headers.get("Content-Type", ""):
                content = resp.content
                if len(content) > 10000:
                    pdf_path = os.path.join(PDF_DIR, f"snifa_{id_desc}.pdf")
                    with open(pdf_path, "wb") as f:
                        f.write(content)
                    
                    # Extraer texto del PDF
                    import subprocess
                    result = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, timeout=30)
                    txt = result.stdout
                    
                    # Buscar datos de producción
                    prod_aut = ""
                    prod_real = ""
                    sup_ton = ""
                    sup_pct = ""
                    periodo = ""
                    
                    m = re.search(r"producción autorizada para el CES es de\s*([\d\.,]+)", txt, re.I)
                    if m:
                        prod_aut = m.group(1)
                    
                    m = re.search(r"Producción en biomasa \(ton\)\*\s*([\d\.,]+)", txt)
                    if m:
                        prod_real = m.group(1)
                    
                    m = re.search(r"Superación \(ton\)\s*([\d\.,]+)", txt)
                    if m:
                        sup_ton = m.group(1)
                    
                    m = re.search(r"Superación \(%\)\s*([\d\.,]+)", txt)
                    if m:
                        sup_pct = m.group(1)
                    
                    m = re.search(r"Período de análisis\s*\(1\)\s*([^\n]+)", txt)
                    if m:
                        periodo = m.group(1).strip()
                    
                    estado = "exito"
                    print(f"OK (aut={prod_aut}, real={prod_real})")
                else:
                    estado = "pdf_invalido"
                    print("PDF inválido")
            else:
                estado = f"http_{resp.status_code}"
                print(f"HTTP {resp.status_code}")
        except Exception as ex:
            estado = f"error:{str(ex)[:50]}"
            print(f"ERROR: {ex}")

        # Guardar resultado incrementalmente
        with open(csv_prod, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["rna", "nombre_centro", "titular", "region", "comuna", "id_descarga", "prod_autorizada_ton", "prod_real_ton", "superacion_ton", "superacion_pct", "periodo", "estado"])
            w.writerow({
                "rna": e["rna"], "nombre_centro": e["nombre_centro"], "titular": e["titular"],
                "region": e["region"], "comuna": e["comuna"], "id_descarga": id_desc,
                "prod_autorizada_ton": prod_aut, "prod_real_ton": prod_real,
                "superacion_ton": sup_ton, "superacion_pct": sup_pct,
                "periodo": periodo, "estado": estado
            })

        time.sleep(0.3)

    print(f"\n=== FASE 3 COMPLETADA ===")
    print(f"PDFs procesados en esta ejecución")


def main():
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "fase1":
        centros = fase1_obtener_centros()
        print(f"\nListo para fase 2. Ejecutar: python3 {sys.argv[0]} fase2")
    
    elif len(sys.argv) > 1 and sys.argv[1] == "fase2":
        centros_path = os.path.join(OUT_DIR, "centros_acuicultura.csv")
        if not os.path.exists(centros_path):
            print("ERROR: Primero ejecute fase1 para generar centros_acuicultura.csv")
            return
        centros = []
        with open(centros_path, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                centros.append(row)
        
        inicio = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        enlaces = fase2_visitar_fichas(centros, inicio)
        print(f"\nListo para fase 3. Ejecutar: python3 {sys.argv[0]} fase3")
    
    elif len(sys.argv) > 1 and sys.argv[1] == "fase3":
        enlaces_path = os.path.join(OUT_DIR, "enlaces_produccion.csv")
        if not os.path.exists(enlaces_path):
            print("ERROR: Primero ejecute fase2 para generar enlaces_produccion.csv")
            return
        enlaces = []
        with open(enlaces_path, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                enlaces.append(row)
        fase3_descargar_pdfs(enlaces)
    
    else:
        print("Uso:")
        print("  python3 descargar_snifa_masivo.py fase1   # Obtener centros de acuicultura")
        print("  python3 descargar_snifa_masivo.py fase2 [inicio]  # Visitar fichas y encontrar enlaces")
        print("  python3 descargar_snifa_masivo.py fase3   # Descargar PDFs y extraer datos")


if __name__ == "__main__":
    main()
