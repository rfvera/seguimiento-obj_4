#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para obtener producción autorizada por RCA de centros salmoneros desde SNIFA.

Procesa centros uno por uno:
1. Busca el centro en el grid de fiscalizaciones de SNIFA por nombre o RNA
2. Visita la ficha del centro para encontrar informes de fiscalización
3. Para cada informe de fiscalización, visita el detalle y busca el enlace de descarga del PDF
4. Descarga el PDF y extrae la producción autorizada por RCA

Salidas:
- salidas/verificacion/snifa/produccion_rca_por_centro.csv: datos de producción autorizada por centro
- salidas/verificacion/snifa/log_produccion_rca.csv: log de progreso
- salidas/verificacion/snifa/pdfs_rca/: PDFs descargados

Uso:
  python3 generar_produccion_rca.py [inicio] [fin]
  Donde inicio y fin son índices en la lista de centros faltantes (opcional, procesa todos si no se especifica)
"""
import csv
import json
import os
import re
import subprocess
import sys
import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://snifa.sma.gob.cl"
GRID_URL = f"{BASE_URL}/Fiscalizacion/ObtenerResultadosGrid"
DESCARGA_URL = f"{BASE_URL}/General/Descargar/"

BASE_DIR = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
OUT_DIR = os.path.join(BASE_DIR, "salidas/verificacion/snifa")
PDF_DIR = os.path.join(OUT_DIR, "pdfs_rca")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)

HEADERS = {
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "X-Requested-With": "XMLHttpRequest",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
}

session = requests.Session()
session.headers.update(HEADERS)


def obtener_pagina_grid(start=0, length=100, filtro_nombre=""):
    """Obtiene una página de resultados del grid de fiscalizaciones."""
    data = (
        f"draw=1&columns%5B0%5D%5Bdata%5D=0&columns%5B0%5D%5Bname%5D=&"
        f"columns%5B0%5D%5Bsearchable%5D=true&columns%5B0%5D%5Borderable%5D=false&"
        f"columns%5B0%5D%5Bsearch%5D%5Bvalue%5D=&columns%5B0%5D%5Bsearch%5D%5Bregex%5D=false&"
        f"columns%5B1%5D%5Bdata%5D=1&columns%5B1%5D%5Bname%5D=&columns%5B1%5D%5Bsearchable%5D=true&"
        f"columns%5B1%5D%5Borderable%5D=true&columns%5B1%5D%5Bsearch%5D%5Bvalue%5D=&"
        f"columns%5B1%5D%5Bsearch%5D%5Bregex%5D=false&order%5B0%5D%5Bcolumn%5D=0&"
        f"order%5B0%5D%5Bdir%5D=asc&start={start}&length={length}&"
        f"search%5Bvalue%5D={filtro_nombre}&search%5Bregex%5D=false&_={int(time.time()*1000)}"
    )
    resp = session.post(GRID_URL, data=data, timeout=60)
    resp.raise_for_status()
    return resp.json()


def limpiar_html(texto):
    """Limpia etiquetas HTML y devuelve texto plano."""
    if not texto:
        return ""
    soup = BeautifulSoup(texto, "html.parser")
    return soup.get_text(" ", strip=True)


def extraer_rna(texto):
    """Extrae el número RNA de un texto tipo 'CES X (RNA 123456)'."""
    m = re.search(r"RNA\s*(\d+)", texto)
    return m.group(1) if m else ""


def buscar_centro_por_nombre(nombre_centro, titular=None):
    """Busca un centro en el grid de fiscalizaciones de SNIFA por nombre."""
    try:
        d = obtener_pagina_grid(start=0, length=100, filtro_nombre=nombre_centro)
        rows = d.get("data", [])
        resultados = []
        for row in rows:
            titular_texto = limpiar_html(row[2])
            uf_texto = limpiar_html(row[4])
            rna = extraer_rna(uf_texto)
            nombre = uf_texto.replace(f"(RNA {rna})", "").strip() if rna else uf_texto
            
            # Filtrar por coincidencia de nombre o titular
            nombre_match = nombre_centro.lower() in nombre.lower() if nombre_centro else False
            titular_match = titular.lower() in titular_texto.lower() if titular else False
            
            if nombre_match or titular_match:
                m_ficha = re.search(r"/UnidadFiscalizable/Ficha/(\d+)", row[4])
                ficha_id = m_ficha.group(1) if m_ficha else ""
                resultados.append({
                    "rna": rna,
                    "nombre_centro": nombre,
                    "titular": titular_texto,
                    "region": limpiar_html(row[5]),
                    "comuna": limpiar_html(row[6]),
                    "ficha_id": ficha_id,
                    "expediente": limpiar_html(row[1]),
                })
        return resultados
    except Exception as e:
        print(f"  Error buscando centro: {e}")
        return []


def visitar_ficha_centro(ficha_id):
    """Visita la ficha de un centro y busca enlaces a informes de fiscalización."""
    if not ficha_id:
        return []
    try:
        url = f"{BASE_URL}/UnidadFiscalizable/Ficha/{ficha_id}"
        resp = session.get(url, timeout=30)
        if resp.status_code != 200:
            return []
        html = resp.text
        # Buscar enlaces a fichas de fiscalización
        enlaces = re.findall(r'/Fiscalizacion/Ficha/(\d+)', html)
        return list(set(enlaces))
    except Exception as e:
        print(f"  Error visitando ficha: {e}")
        return []


def visitar_ficha_fiscalizacion(id_fiscalizacion):
    """Visita una ficha de fiscalización y busca el enlace de descarga del PDF de producción."""
    try:
        url = f"{BASE_URL}/Fiscalizacion/Ficha/{id_fiscalizacion}"
        resp = session.get(url, timeout=30)
        if resp.status_code != 200:
            return None, None
        html = resp.text
        # Buscar enlaces de descarga
        enlaces_descarga = re.findall(r'/General/Descargar/(\d+)', html)
        # También buscar si menciona producción autorizada
        tiene_produccion = "producción" in html.lower() or "produccion" in html.lower()
        return enlaces_descarga, tiene_produccion
    except Exception as e:
        print(f"  Error visitando fiscalización: {e}")
        return None, None


def descargar_y_extraer_produccion(id_descarga):
    """Descarga un PDF y extrae la producción autorizada por RCA."""
    try:
        resp = session.get(f"{DESCARGA_URL}{id_descarga}", timeout=60)
        if resp.status_code != 200:
            return None, f"http_{resp.status_code}"
        
        content_type = resp.headers.get("Content-Type", "")
        if "application/pdf" not in content_type:
            return None, "no_pdf"
        
        content = resp.content
        if len(content) < 10000:
            return None, "pdf_pequeno"
        
        # Guardar PDF
        pdf_path = os.path.join(PDF_DIR, f"snifa_rca_{id_descarga}.pdf")
        with open(pdf_path, "wb") as f:
            f.write(content)
        
        # Extraer texto con pdftotext
        result = subprocess.run(
            ["pdftotext", "-layout", pdf_path, "-"],
            capture_output=True, text=True, timeout=30
        )
        txt = result.stdout
        
        # Buscar producción autorizada
        prod_autorizada = ""
        m = re.search(r"producción autorizada para el CES es de\s*([\d\.,]+)", txt, re.I)
        if m:
            prod_autorizada = m.group(1)
        
        # Buscar RCA
        rca = ""
        m = re.search(r"RCA\s*(\d+/\d+-[A-Z])", txt, re.I)
        if m:
            rca = m.group(1)
        
        # Buscar nombre del centro
        nombre_centro = ""
        m = re.search(r"CES\s+([A-ZÁÉÍÓÚÜÑ0-9\s]+?)\s*\(RNA", txt, re.I)
        if m:
            nombre_centro = m.group(1).strip()
        
        # Buscar titular
        titular = ""
        m = re.search(r"Titular:\s*([A-ZÁÉÍÓÚÜÑ0-9\s\.\-]+?)(?:\s*RUT|\s*Registro|\n)", txt, re.I)
        if m:
            titular = m.group(1).strip()
        
        return {
            "prod_autorizada": prod_autorizada,
            "rca": rca,
            "nombre_centro": nombre_centro,
            "titular": titular,
            "pdf_path": pdf_path,
        }, "exito"
    except Exception as e:
        return None, f"error:{str(e)[:50]}"


def cargar_progreso(log_path):
    """Carga el conjunto de centros ya procesados."""
    procesados = set()
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                procesados.add(row["codigo_centro"])
    return procesados


def main():
    # Cargar tabla de centros
    centros_path = os.path.join(BASE_DIR, "salidas/verificacion/centros_salmon_acs_zona.csv")
    centros = {}
    with open(centros_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            centros[r["codigo_centro"].strip()] = r

    # Cargar centros con DS (ya tienen datos de peces autorizados)
    ds_path = os.path.join(BASE_DIR, "salidas/verificacion/densidades/ds_por_centro.csv")
    ds_centros = set()
    if os.path.exists(ds_path):
        with open(ds_path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ds_centros.add(r["codigo_centro"].strip())

    # Centros faltantes (sin DS)
    faltantes = [c for c in centros if c not in ds_centros]
    print(f"Total centros en tabla: {len(centros)}")
    print(f"Centros con DS: {len(ds_centros)}")
    print(f"Centros faltantes (sin DS): {len(faltantes)}")

    # Cargar progreso previo
    log_path = os.path.join(OUT_DIR, "log_produccion_rca.csv")
    procesados = cargar_progreso(log_path)
    print(f"Ya procesados previamente: {len(procesados)}")

    # Filtrar centros ya procesados
    faltantes = [c for c in faltantes if c not in procesados]
    print(f"Centros restantes por procesar: {len(faltantes)}")

    # CSV de salida
    prod_path = os.path.join(OUT_DIR, "produccion_rca_por_centro.csv")
    fieldnames = [
        "codigo_centro", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna",
        "rna", "produccion_autorizada_rca_t", "rca", "nombre_centro_snifa", "titular_snifa",
        "periodo", "fuente", "estado", "pdf_path"
    ]
    if not os.path.exists(prod_path):
        with open(prod_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()

    exitos = 0
    fallos = 0
    no_encontrados = 0

    for i, codigo_centro in enumerate(faltantes):
        cen = centros[codigo_centro]
        nombre_centro = cen.get("nombre_centro", f"Centro {codigo_centro}")
        titular = cen.get("titular", "")

        print(f"  [{i+1}/{len(faltantes)}] {codigo_centro}: {nombre_centro[:50]}", end=" ... ")

        # Buscar en SNIFA
        resultados = buscar_centro_por_nombre(nombre_centro, titular)

        if not resultados:
            print("NO ENCONTRADO EN SNIFA")
            no_encontrados += 1
            # Guardar log
            with open(log_path, "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["codigo_centro", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna", "estado"])
                w.writerow({
                    "codigo_centro": codigo_centro,
                    "nombre_centro": nombre_centro,
                    "titular": titular,
                    "zona_mf": cen.get("zona_mf", ""),
                    "acs": cen.get("acs", ""),
                    "region": cen.get("region", ""),
                    "comuna": cen.get("comuna", ""),
                    "estado": "no_encontrado_en_snifa",
                })
            continue

        # Tomar el primer resultado (el más relevante)
        r = resultados[0]
        ficha_id = r["ficha_id"]

        # Visitar ficha del centro para encontrar informes de fiscalización
        enlaces_fiscalizacion = visitar_ficha_centro(ficha_id)

        if not enlaces_fiscalizacion:
            print("SIN FISCALIZACIONES")
            estado = "sin_fiscalizaciones"
        else:
            estado = "con_fiscalizaciones"
            # Para cada informe de fiscalización, buscar producción autorizada
            produccion_encontrada = False
            for id_fiscalizacion in enlaces_fiscalizacion[:5]:  # Limitar a 5 por centro
                enlaces_descarga, tiene_produccion = visitar_ficha_fiscalizacion(id_fiscalizacion)
                
                if enlaces_descarga and tiene_produccion:
                    for id_desc in enlaces_descarga[:3]:  # Probar los primeros 3
                        datos, estado_desc = descargar_y_extraer_produccion(id_desc)
                        if datos and datos.get("prod_autorizada"):
                            # Guardar resultado
                            with open(prod_path, "a", newline="", encoding="utf-8") as f:
                                w = csv.DictWriter(f, fieldnames=fieldnames)
                                w.writerow({
                                    "codigo_centro": codigo_centro,
                                    "nombre_centro": nombre_centro,
                                    "titular": titular,
                                    "zona_mf": cen.get("zona_mf", ""),
                                    "acs": cen.get("acs", ""),
                                    "region": cen.get("region", ""),
                                    "comuna": cen.get("comuna", ""),
                                    "rna": r["rna"],
                                    "produccion_autorizada_rca_t": datos["prod_autorizada"],
                                    "rca": datos.get("rca", ""),
                                    "nombre_centro_snifa": datos.get("nombre_centro", ""),
                                    "titular_snifa": datos.get("titular", ""),
                                    "periodo": "",
                                    "fuente": "SNIFA (Informe de Fiscalización Ambiental)",
                                    "estado": "exito",
                                    "pdf_path": datos["pdf_path"],
                                })
                            print(f"ENCONTRADO (RCa={datos['prod_autorizada']}t)")
                            exitos += 1
                            produccion_encontrada = True
                            break
                    
                    if produccion_encontrada:
                        break

            if not produccion_encontrada:
                print("SIN PRODUCCION EN FISCALIZACIONES")
                estado = "sin_produccion_en_fiscalizaciones"

        # Guardar log
        with open(log_path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["codigo_centro", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna", "estado"])
            w.writerow({
                "codigo_centro": codigo_centro,
                "nombre_centro": nombre_centro,
                "titular": titular,
                "zona_mf": cen.get("zona_mf", ""),
                "acs": cen.get("acs", ""),
                "region": cen.get("region", ""),
                "comuna": cen.get("comuna", ""),
                "estado": estado,
            })

        if estado == "exito":
            exitos += 1
        elif estado == "no_encontrado_en_snifa":
            no_encontrados += 1
        else:
            fallos += 1

        time.sleep(0.5)  # Rate limiting

        # Checkpoint cada 10 centros
        if (i + 1) % 10 == 0:
            print(f"\n  Checkpoint: {i+1} procesados, {exitos} exitos, {fallos} fallos, {no_encontrados} no encontrados")

    print(f"\n=== PROCESAMIENTO COMPLETADO ===")
    print(f"Exitosos: {exitos}")
    print(f"Fallos: {fallos}")
    print(f"No encontrados en SNIFA: {no_encontrados}")
    print(f"Datos guardados en: {prod_path}")
    print(f"Log guardado en: {log_path}")


if __name__ == "__main__":
    main()
