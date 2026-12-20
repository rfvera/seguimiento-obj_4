#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para obtener producción autorizada y real de centros desde SNIFA.
Procesa centros uno por uno, buscando en el grid de fiscalizaciones de SNIFA.

Flujo por centro:
1. Buscar en el grid de fiscalizaciones por nombre de centro o titular
2. Visitar la ficha del centro (UnidadFiscalizable/Ficha/{id})
3. Buscar enlaces a informes de fiscalización
4. Para cada informe, visitar la ficha y buscar enlaces de descarga de PDF
5. Descargar el PDF y extraer producción autorizada y real

Salidas:
- salidas/verificacion/snifa/produccion_rca_por_centro.csv: datos extraídos
- salidas/verificacion/snifa/log_produccion_rca.csv: log de progreso
- salidas/verificacion/snifa/pdfs_rca/: PDFs descargados

Uso:
  python3 obtener_produccion_rca_individual.py [archivo_centros] [inicio] [fin]
  
Ejemplo:
  python3 obtener_produccion_rca_individual.py salidas/verificacion/snifa/grupos_centros/grupo_001_centros.csv 0 30
"""
import csv
import os
import re
import subprocess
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


def obtener_pagina_grid(start=0, length=50, filtro_nombre=""):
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
    m = re.search(r'RNA\s*(\d+)', texto)
    return m.group(1) if m else ""


def buscar_centro_por_nombre(nombre_centro, titular=None):
    """Busca un centro en el grid de fiscalizaciones de SNIFA por nombre."""
    try:
        d = obtener_pagina_grid(start=0, length=50, filtro_nombre=nombre_centro)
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
                m_ficha = re.search(r'/UnidadFiscalizable/Ficha/(\d+)', row[4])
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
        print(f"    Error buscando centro: {e}")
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
        enlaces = re.findall(r'/Fiscalizacion/Ficha/(\d+)', html)
        return list(set(enlaces))
    except Exception as e:
        print(f"    Error visitando ficha: {e}")
        return []


def visitar_ficha_fiscalizacion(id_fiscalizacion):
    """Visita una ficha de fiscalización y busca enlaces de descarga de PDF."""
    try:
        url = f"{BASE_URL}/Fiscalizacion/Ficha/{id_fiscalizacion}"
        resp = session.get(url, timeout=30)
        if resp.status_code != 200:
            return None, None
        html = resp.text
        enlaces_descarga = re.findall(r'/General/Descargar/(\d+)', html)
        tiene_produccion = "producción" in html.lower() or "produccion" in html.lower()
        return enlaces_descarga, tiene_produccion
    except Exception as e:
        print(f"    Error visitando fiscalización: {e}")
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
        
        pdf_path = os.path.join(PDF_DIR, f"snifa_rca_{id_descarga}.pdf")
        with open(pdf_path, "wb") as f:
            f.write(content)
        
        result = subprocess.run(
            ["pdftotext", "-layout", pdf_path, "-"],
            capture_output=True, text=True, timeout=30
        )
        txt = result.stdout
        
        prod_autorizada = ""
        m = re.search(r"producción autorizada para el CES es de\s*([\d\.,]+)", txt, re.I)
        if m:
            prod_autorizada = m.group(1)
        
        prod_real = ""
        m = re.search(r"Producción en biomasa \(ton\)\*\s*([\d\.,]+)", txt)
        if m:
            prod_real = m.group(1)
        
        sup_ton = ""
        m = re.search(r"Superación \(ton\)\s*([\d\.,]+)", txt)
        if m:
            sup_ton = m.group(1)
        
        sup_pct = ""
        m = re.search(r"Superación \(%\)\s*([\d\.,]+)", txt)
        if m:
            sup_pct = m.group(1)
        
        periodo = ""
        m = re.search(r"Período de análisis\s*\(1\)\s*([^\n]+)", txt)
        if m:
            periodo = m.group(1).strip()
        
        nombre_centro = ""
        m = re.search(r"CES\s+([A-ZÁÉÍÓÚÜÑ0-9\s]+?)\s*\(RNA", txt, re.I)
        if m:
            nombre_centro = m.group(1).strip()
        
        titular = ""
        m = re.search(r"Titular:\s*([A-ZÁÉÍÓÚÜÑ0-9\s\.\-]+?)(?:\s*RUT|\s*Registro|\n)", txt, re.I)
        if m:
            titular = m.group(1).strip()
        
        return {
            "prod_autorizada": prod_autorizada,
            "prod_real": prod_real,
            "sup_ton": sup_ton,
            "sup_pct": sup_pct,
            "periodo": periodo,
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


def cargar_centros_desde_csv(path):
    """Carga centros desde un archivo CSV de grupo."""
    centros = []
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            centros.append(row)
    return centros


def guardar_resultado(prod_path, resultado):
    """Guarda un resultado en el CSV de producción."""
    fieldnames = [
        "rna", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna",
        "id_descarga", "prod_autorizada_rca_t", "prod_real_t",
        "sup_ton", "sup_pct", "periodo", "fuente", "estado", "pdf_path"
    ]
    archivo_existe = os.path.exists(prod_path)
    with open(prod_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if not archivo_existe or os.path.getsize(prod_path) == 0:
            w.writeheader()
        w.writerow(resultado)


def guardar_log(log_path, entrada):
    """Guarda una entrada en el log de progreso."""
    fieldnames = ["codigo_centro", "nombre_centro", "titular", "zona_mf", "acs", "region", "comuna", "estado"]
    archivo_existe = os.path.exists(log_path)
    with open(log_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if not archivo_existe or os.path.getsize(log_path) == 0:
            w.writeheader()
        w.writerow(entrada)


def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Uso: python3 obtener_produccion_rca_individual.py <archivo_centros.csv> [inicio] [fin]")
        print("Ejemplo: python3 obtener_produccion_rca_individual.py salidas/verificacion/snifa/grupos_centros/grupo_001_centros.csv 0 30")
        return
    
    archivo_centros = sys.argv[1]
    inicio = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    fin = int(sys.argv[3]) if len(sys.argv) > 3 else None
    
    centros = cargar_centros_desde_csv(archivo_centros)
    if fin:
        centros = centros[inicio:fin]
    else:
        centros = centros[inicio:]
    
    print(f"Procesando {len(centros)} centros del archivo {archivo_centros}")
    
    prod_path = os.path.join(OUT_DIR, "produccion_rca_por_centro.csv")
    log_path = os.path.join(OUT_DIR, "log_produccion_rca.csv")
    
    procesados = cargar_progreso(log_path)
    
    exitos = 0
    fallos = 0
    no_encontrados = 0
    
    for i, c in enumerate(centros):
        codigo_centro = c["codigo_centro"].strip()
        
        if codigo_centro in procesados:
            continue
        
        nombre_centro = c.get("nombre_centro", f"Centro {codigo_centro}")
        titular = c.get("titular", "")
        
        print(f"  [{i+1:2d}/{len(centros)}] {codigo_centro}: {nombre_centro[:50]}", end=" ... ")
        
        resultados = buscar_centro_por_nombre(nombre_centro, titular)
        
        if not resultados:
            print("NO ENCONTRADO EN SNIFA")
            no_encontrados += 1
            guardar_log(log_path, {
                "codigo_centro": codigo_centro,
                "nombre_centro": nombre_centro,
                "titular": titular,
                "zona_mf": c.get("zona_mf", ""),
                "acs": c.get("acs", ""),
                "region": c.get("region", ""),
                "comuna": c.get("comuna", ""),
                "estado": "no_encontrado_en_snifa",
            })
            continue
        
        r = resultados[0]
        ficha_id = r["ficha_id"]
        
        enlaces_fiscalizacion = visitar_ficha_centro(ficha_id)
        
        if not enlaces_fiscalizacion:
            print("SIN FISCALIZACIONES")
            fallos += 1
            guardar_log(log_path, {
                "codigo_centro": codigo_centro,
                "nombre_centro": nombre_centro,
                "titular": titular,
                "zona_mf": c.get("zona_mf", ""),
                "acs": c.get("acs", ""),
                "region": c.get("region", ""),
                "comuna": c.get("comuna", ""),
                "estado": "sin_fiscalizaciones",
            })
            continue
        
        produccion_encontrada = False
        for id_fiscalizacion in enlaces_fiscalizacion[:5]:
            enlaces_descarga, tiene_produccion = visitar_ficha_fiscalizacion(id_fiscalizacion)
            
            if enlaces_descarga and tiene_produccion:
                for id_desc in enlaces_descarga[:3]:
                    datos, estado = descargar_y_extraer_produccion(id_desc)
                    if datos and datos.get("prod_autorizada"):
                        guardar_resultado(prod_path, {
                            "rna": r["rna"],
                            "nombre_centro": nombre_centro,
                            "titular": titular,
                            "zona_mf": c.get("zona_mf", ""),
                            "acs": c.get("acs", ""),
                            "region": c.get("region", ""),
                            "comuna": c.get("comuna", ""),
                            "id_descarga": id_desc,
                            "prod_autorizada_rca_t": datos["prod_autorizada"],
                            "prod_real_t": datos["prod_real"],
                            "sup_ton": datos["sup_ton"],
                            "sup_pct": datos["sup_pct"],
                            "periodo": datos["periodo"],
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
            fallos += 1
            guardar_log(log_path, {
                "codigo_centro": codigo_centro,
                "nombre_centro": nombre_centro,
                "titular": titular,
                "zona_mf": c.get("zona_mf", ""),
                "acs": c.get("acs", ""),
                "region": c.get("region", ""),
                "comuna": c.get("comuna", ""),
                "estado": "sin_produccion_en_fiscalizaciones",
            })
        
        time.sleep(0.5)
    
    print(f"\n=== RESUMEN ===")
    print(f"Exitosos: {exitos}")
    print(f"Fallos: {fallos}")
    print(f"No encontrados en SNIFA: {no_encontrados}")
    print(f"Datos guardados en: {prod_path}")
    print(f"Log guardado en: {log_path}")


if __name__ == "__main__":
    main()
