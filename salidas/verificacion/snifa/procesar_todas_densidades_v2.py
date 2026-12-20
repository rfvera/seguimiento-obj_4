#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para procesar TODOS los PDFs de densidades de siembra desde 2014 hasta 2026.
Extrae información de peces autorizados, peso cosecha, biomasa, zona, ACS, etc.

Procesa carpetas de forma recursiva y guarda todo en un CSV consolidado con
guardado incremental para poder reanudar si se interrumpe.
"""
import csv
import os
import re
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/densidades de siembra"
OUTPUT_FILE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa/densidades_todos_periodos.csv"
LOG_FILE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa/log_procesamiento_densidades.csv"
CHECKPOINT_FILE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4/salidas/verificacion/snifa/checkpoint_densidades.txt"

def extraer_texto_pdf(pdf_path):
    """Extrae texto de un PDF usando pdftotext."""
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", pdf_path, "-"],
            capture_output=True, text=True, timeout=30
        )
        return result.stdout
    except Exception:
        return ""

def extraer_datos_desde_pdf(pdf_path, periodo, carpeta_origen):
    """
    Extrae datos de densidad de siembra de un PDF de informe IT_DAC.
    Retorna lista de diccionarios con los datos de cada centro.
    """
    txt = extraer_texto_pdf(pdf_path)
    if not txt or len(txt) < 100:
        return []

    resultados = []

    # Patrón 1: Buscar códigos de centro (6 dígitos que empiezan con 1) seguidos de peces
    # Patrón común en los informes DS de 2025-11 y 2026-05
    for linea in txt.split('\n'):
        # Buscar códigos de centro (6 dígitos que empiezan con 1)
        matches = re.finditer(r'\b(1\d{5})\b', linea)
        for match in matches:
            codigo = match.group(1)
            if codigo.startswith('1') and len(codigo) == 6:
                # Buscar peces en la misma línea
                peces_match = re.search(r'(\d{1,3}(?:\.\d{3})*)', linea)
                if peces_match:
                    peces_str = peces_match.group(1).replace('.', '')
                    try:
                        peces = int(peces_str)
                        if 1000 <= peces <= 50000000:
                            # Buscar peso cosecha
                            peso_match = re.search(r'(\d+[.,]\d{1,2})\s*(?:kg|kg/m3|kg/m²)?', linea)
                            peso_cosecha = peso_match.group(1) if peso_match else ''

                            # Buscar especie
                            especie = ''
                            esp_match = re.search(r'(Salmón|Trucha|Coho|Atlántico|arcoíris)', linea, re.IGNORECASE)
                            if esp_match:
                                especie = esp_match.group(0)

                            resultados.append({
                                'codigo_centro': codigo,
                                'nombre_centro': '',
                                'titular': '',
                                'zona_mf': '',
                                'acs': '',
                                'region': '',
                                'comuna': '',
                                'periodo': carpeta_origen,
                                'peces_autorizados': peces,
                                'peso_cosecha_kg': peso_cosecha,
                                'biomasa_ciclo_t': '',
                                'especie': especie,
                                'fuente_capacidad': 'DS (Informe IFOP de Densidades de Siembra)',
                                'fuente_produccion_real': '',
                                'archivo_ds': os.path.basename(pdf_path),
                                'carpeta_origen': carpeta_origen
                            })
                    except:
                        pass

    # Patrón 2: Buscar tablas con formato de 2023 y 2024
    # Buscar líneas que contengan "N° de peces a sembrar" o similar
    for i, linea in enumerate(lineas):
        if 'peces a sembrar' in linea.lower() or 'peces máximo' in linea.lower():
            # Buscar en las siguientes líneas códigos de centro y peces
            for j in range(i+1, min(i+10, len(lineas))):
                linea_siguiente = lineas[j]
                match = re.search(r'\b(1\d{5})\b', linea_siguiente)
                if match:
                    codigo = match.group(1)
                    if codigo.startswith('1') and len(codigo) == 6:
                        # Buscar peces en la misma línea
                        peces_match = re.search(r'(\d{1,3}(?:\.\d{3})*)', linea_siguiente)
                        if peces_match:
                            peces_str = peces_match.group(1).replace('.', '')
                            try:
                                peces = int(peces_str)
                                if 1000 <= peces <= 50000000:
                                    # Buscar peso cosecha
                                    peso_match = re.search(r'(\d+[.,]\d{1,2})', linea_siguiente)
                                    peso_cosecha = peso_match.group(1) if peso_match else ''

                                    # Buscar especie
                                    especie = ''
                                    esp_match = re.search(r'(Salmón|Trucha|Coho|Atlántico|arcoíris)', linea_siguiente, re.IGNORECASE)
                                    if esp_match:
                                        especie = esp_match.group(0)

                                    # Evitar duplicados
                                    ya_existe = any(r['codigo_centro'] == codigo and r['periodo'] == carpeta_origen for r in resultados)
                                    if not ya_existe:
                                        resultados.append({
                                            'codigo_centro': codigo,
                                            'nombre_centro': '',
                                            'titular': '',
                                            'zona_mf': '',
                                            'acs': '',
                                            'region': '',
                                            'comuna': '',
                                            'periodo': carpeta_origen,
                                            'peces_autorizados': peces,
                                            'peso_cosecha_kg': peso_cosecha,
                                            'biomasa_ciclo_t': '',
                                            'especie': especie,
                                            'fuente_capacidad': 'DS (Informe IFOP de Densidades de Siembra)',
                                            'fuente_produccion_real': '',
                                            'archivo_ds': os.path.basename(pdf_path),
                                            'carpeta_origen': carpeta_origen
                                        })
                            except:
                                pass

    return resultados

def main():
    # Encontrar todas las carpetas con fechas
    carpetas = [d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d)) and d[:8].isdigit()]
    carpetas.sort(reverse=True)

    # Cargar progreso previo si existe
    procesados = set()
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, 'r') as f:
            for linea in f:
                procesados.add(linea.strip())

    todos_resultados = []
    total_pdfs = 0
    total_centros = 0

    for carpeta in carpetas:
        carpeta_path = os.path.join(BASE_DIR, carpeta)

        # Buscar PDFs recursivamente
        archivos_pdf = []
        for root, dirs, files in os.walk(carpeta_path):
            for f in files:
                if f.endswith('.pdf'):
                    archivos_pdf.append(os.path.join(root, f))

        if not archivos_pdf:
            continue

        print(f"Procesando carpeta {carpeta}: {len(archivos_pdf)} PDFs")

        for pdf_path in archivos_pdf:
            # Verificar si ya se procesó
            if pdf_path in procesados:
                continue

            try:
                datos = extraer_datos_desde_pdf(pdf_path, carpeta, carpeta_path)
                todos_resultados.extend(datos)
                total_pdfs += 1
                total_centros += len(datos)

                # Marcar como procesado
                procesados.add(pdf_path)
                with open(CHECKPOINT_FILE, 'a') as f:
                    f.write(pdf_path + '\n')

                # Mostrar progreso cada 50 PDFs
                if total_pdfs % 50 == 0:
                    print(f"  Procesados {total_pdfs} PDFs, {len(todos_resultados)} centros encontrados...")

            except Exception as e:
                print(f"  Error procesando {pdf_path}: {e}")

    # Eliminar duplicados
    vistos = set()
    resultados_finales = []
    for r in todos_resultados:
        clave = (r['codigo_centro'], r['periodo'])
        if clave not in vistos:
            vistos.add(clave)
            resultados_finales.append(r)

    # Escribir CSV
    fieldnames = [
        'codigo_centro', 'nombre_centro', 'titular', 'zona_mf', 'acs',
        'region', 'comuna', 'periodo', 'peces_autorizados', 'peso_cosecha_kg',
        'biomasa_ciclo_t', 'produccion_autorizada_rca_t', 'produccion_real_t',
        'diferencia_t', 'fuente_capacidad', 'fuente_produccion_real', 'especie',
        'archivo_ds', 'carpeta_origen'
    ]

    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in resultados_finales:
            writer.writerow(r)

    print(f"\n=== RESUMEN FINAL ===")
    print(f"Total PDFs procesados: {total_pdfs}")
    print(f"Total centros únicos: {len(resultados_finales)}")
    print(f"Archivo guardado: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
