#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Descarga de informes de producción desde SNIFA probando IDs secuenciales.

Rango objetivo: 1104420000 a 1104420999 (donde ya se encontró información de producción).

Para cada ID válido que devuelva PDF:
1. Extrae texto con pdftotext
2. Busca datos de producción (autorizada, real, superación)
3. Guarda los resultados incrementalmente

Salidas:
- salidas/verificacion/snifa/descarga_secuencial_log.csv — log de qué IDs funcionan
- salidas/verificacion/snifa/produccion_secuencial.csv — datos de producción extraídos
- salidas/verificacion/snifa/pdfs_secuenciales/ — PDFs descargados
"""
import csv
import os
import re
import subprocess
import time
import requests

BASE_URL = "https://snifa.sma.gob.cl"
DESCARGA_URL = f"{BASE_URL}/General/Descargar/"

OUT_DIR = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa"
PDF_DIR = os.path.join(OUT_DIR, "pdfs_secuenciales")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
}

session = requests.Session()
session.headers.update(HEADERS)


def limpiar_texto(texto):
    """Limpia texto extraído de PDF."""
    return texto.replace("\n", " ").replace("\r", " ").strip()


def extraer_datos_produccion(txt):
    """Extrae datos de producción de un texto de PDF."""
    resultado = {
        "prod_autorizada": "",
        "prod_real": "",
        "superacion_ton": "",
        "superacion_pct": "",
        "periodo": "",
        "estado": "sin_datos",
    }

    # Producción autorizada
    m = re.search(r"producción autorizada para el CES es de\s*([\d\.,]+)", txt, re.I)
    if m:
        resultado["prod_autorizada"] = m.group(1)
        resultado["estado"] = "exito"

    # Producción real (biomasa en biomasa (ton)*)
    m = re.search(r"Producción en biomasa \(ton\)\*\s*([\d\.,]+)", txt)
    if m:
        resultado["prod_real"] = m.group(1)

    # Superación en toneladas
    m = re.search(r"Superación \(ton\)\s*([\d\.,]+)", txt)
    if m:
        resultado["superacion_ton"] = m.group(1)

    # Superación en porcentaje
    m = re.search(r"Superación \(%\)\s*([\d\.,]+)", txt)
    if m:
        resultado["superacion_pct"] = m.group(1)

    # Período de análisis
    m = re.search(r"Período de análisis\s*\(1\)\s*([^\n]+)", txt)
    if m:
        resultado["periodo"] = limpiar_texto(m.group(1))[:100]

    # Extraer RNA del centro si está presente
    m = re.search(r"RNA\s*(\d+)", txt)
    resultado["rna"] = m.group(1) if m else ""

    # Extraer nombre del centro
    m = re.search(r"CES\s+([A-ZÁÉÍÓÚÜÑ0-9\s]+?)\s*\(RNA", txt, re.I)
    if m:
        resultado["nombre_centro"] = m.group(1).strip()
    else:
        resultado["nombre_centro"] = ""

    # Extraer titular
    m = re.search(r"Titular:\s*([A-ZÁÉÍÓÚÜÑ0-9\s\.\-]+?)(?:\s*RUT|\s*Registro|\n)", txt, re.I)
    if m:
        resultado["titular"] = m.group(1).strip()
    else:
        resultado["titular"] = ""

    return resultado


def intentar_descargar(id_desc):
    """Intenta descargar un documento por ID y extrae datos de producción si es un informe de producción."""
    try:
        resp = session.get(f"{DESCARGA_URL}{id_desc}", timeout=60)
        if resp.status_code != 200:
            return None, f"http_{resp.status_code}"

        content_type = resp.headers.get("Content-Type", "")
        if "application/pdf" not in content_type:
            return None, "no_pdf"

        content = resp.content
        if len(content) < 10000:
            return None, "pdf_pequeno"

        # Guardar PDF
        pdf_path = os.path.join(PDF_DIR, f"snifa_{id_desc}.pdf")
        with open(pdf_path, "wb") as f:
            f.write(content)

        # Extraer texto con pdftotext
        result = subprocess.run(
            ["pdftotext", "-layout", pdf_path, "-"],
            capture_output=True, text=True, timeout=30
        )
        txt = result.stdout

        # Verificar que sea un informe de producción máxima
        if "producción autorizada" not in txt.lower() and "producción máxima" not in txt.lower():
            return None, "no_informe_produccion"

        datos = extraer_datos_produccion(txt)
        datos["id_descarga"] = str(id_desc)
        datos["pdf_path"] = pdf_path

        return datos, "exito"

    except Exception as e:
        return None, f"error:{str(e)[:50]}"


def main():
    # Rango de IDs a probar (ajustable)
    id_inicio = int(os.environ.get("SNIFA_ID_INICIO", "1104420000"))
    id_fin = int(os.environ.get("SNIFA_ID_FIN", "1104420500"))
    paso = int(os.environ.get("SNIFA_PASO", "1"))

    log_path = os.path.join(OUT_DIR, "descarga_secuencial_log.csv")
    prod_path = os.path.join(OUT_DIR, "produccion_secuencial.csv")

    # Cargar progreso previo
    ya_procesados = set()
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                ya_procesados.add(row["id_descarga"])

    if not os.path.exists(log_path):
        with open(log_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id_descarga", "estado"])
            w.writeheader()

    if not os.path.exists(prod_path):
        with open(prod_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id_descarga", "rna", "nombre_centro", "titular",
                                              "prod_autorizada", "prod_real", "superacion_ton",
                                              "superacion_pct", "periodo", "estado", "pdf_path"])
            w.writeheader()

    exitos = 0
    fallos = 0
    ya_estaban = 0

    for id_desc in range(id_inicio, id_fin + 1, paso):
        if str(id_desc) in ya_procesados:
            ya_estaban += 1
            continue

        datos, estado = intentar_descargar(id_desc)

        # Guardar log
        with open(log_path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id_descarga", "estado"])
            w.writerow({"id_descarga": id_desc, "estado": estado})

        if estado == "exito":
            exitos += 1
            print(f"  [OK] ID {id_desc}: {datos['nombre_centro'][:50]} | RNA={datos['rna']} | aut={datos['prod_autorizada']} | real={datos['prod_real']} | sup={datos['superacion_ton']}")

            with open(prod_path, "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["id_descarga", "rna", "nombre_centro", "titular",
                                                  "prod_autorizada", "prod_real", "superacion_ton",
                                                  "superacion_pct", "periodo", "estado", "pdf_path"])
                w.writerow(datos)
        else:
            fallos += 1
            if fallos % 20 == 0:
                print(f"  ... {fallos} fallos acumulados (IDs {id_desc - fallos * paso}-{id_desc})")

        time.sleep(0.2)  # Rate limiting

        # Guardar checkpoint cada 50 IDs
        if (id_desc - id_inicio) % 50 == 0:
            print(f"  Checkpoint: ID {id_desc}, exitos={exitos}, fallos={fallos}")

    print(f"\n=== DESCARGA SECUENCIAL COMPLETADA ===")
    print(f"Rango: {id_inicio} a {id_fin}")
    print(f"Ya procesados (skip): {ya_estaban}")
    print(f"Exitos (informes de producción): {exitos}")
    print(f"Fallos/no-informe: {fallos}")
    print(f"Log: {log_path}")
    print(f"Producción: {prod_path}")


if __name__ == "__main__":
    main()
