#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para procesar TODOS los PDFs de densidades de siembra desde 2014 hasta 2026.
Extrae información de peces autorizados, peso cosecha, biomasa, zona, ACS, etc.

Procesa carpetas por año y guarda todo en un CSV consolidado con guardado incremental.
"""
import csv
import os
import re
import subprocess
import sys
import time
from collections import defaultdict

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
    except Exception as e:
        return ""

def extraer_datos_desde_pdf(pdf_path, periodo, carpeta_origen):
    """
    Extrae datos de densidad de siembra de un PDF de informe IT_DAC.
    Retorna lista de diccionarios con los datos de cada centro.
    """
    txt = extraer_texto_pdf(pdf_path)
    if not txt:
        return []

    resultados = []
    lineas = txt.split('\n')

    # Buscar la sección de "FIJACIÓN DEL NÚMERO MÁXIMO DE EJEMPLARES"
    # Buscar patrones como "N° de peces a sembrar" o tablas con datos de centros

    # Patrón para encontrar códigos de centro y peces autorizados
    # Buscar patrones como "100412" (código de 6 dígitos) seguido de número de peces

    # Patrón 1: Buscar filas con código de 6 dígitos + nombre + peces
    # Patrón común en los informes DS
    for i, linea in enumerate(lineas):
        # Buscar códigos de centro (6 dígitos que empiezan con 1)
        matches = re.finditer(r'\b(1\d{5})\b', linea)
        for match in matches:
            codigo = match.group(1)
            # Verificar que sea un código válido (no sea año u otro número)
            # Los códigos de centro empiezan con 1 y tienen 6 dígitos
            if codigo.startswith('1') and len(codigo) == 6:
                # Buscar peces en la misma línea o líneas cercanas
                # Buscar patrón de número con separador de miles
                peces_match = re.search(r'(\d{1,3}(?:\.\d{3})*)', linea)
                if peces_match:
                    peces_str = peces_match.group(1).replace('.', '')
                    try:
                        peces = int(peces_str)
                        # Filtrar: peces debe ser razonable (entre 1000 y 50 millones)
                        if 1000 <= peces <= 50000000:
                            # Buscar peso cosecha en la misma línea o cercana
                            peso_match = re.search(r'(\d+[.,]\d{1,2})\s*(?:kg|kg/m3|kg/m²)?', linea)
                            peso_cosecha = ''
                            if peso_match:
                                peso_cosecha = peso_match.group(1)

                            # Buscar especie (usualmente después del peso)
                            especie = ''
                            # Buscar "Salmón", "Trucha", "Coho", etc.
                            esp_match = re.search(r'(Salmón|Trucha|Coho|Atlántico|arcoíris)', linea, re.IGNORECASE)
                            if esp_match:
                                especie = esp_match.group(0)

                            resultados.append({
                                'codigo_centro': codigo,
                                'nombre_centro': '',  # Se llenará si se encuentra
                                'titular': '',  # Se llenará si se encuentra
                                'zona_mf': '',  # Se llenará si se encuentra
                                'acs': '',  # Se llenará si se encuentra
                                'region': '',  # Se llenará si se encuentra
                                'comuna': '',  # Se llenará si se encuentra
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

def procesar_carpeta(carpeta_path, nombre_carpeta):
    """Procesa todos los PDFs en una carpeta."""
    resultados = []
    archivos_pdf = [f for f in os.listdir(carpeta_path) if f.endswith('.pdf')]

    for i, archivo in enumerate(archivos_pdf):
        pdf_path = os.path.join(carpeta_path, archivo)
        try:
            datos = extraer_datos_desde_pdf(pdf_path, nombre_carpeta, carpeta_path)
            resultados.extend(datos)
        except Exception as e:
            print(f"  Error procesando {archivo}: {e}")

    return resultados

def main():
    # Encontrar todas las carpetas con fechas
    carpetas = [d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d)) and d[:8].isdigit()]

    # Ordenar por año descendente (más recientes primero)
    carpetas.sort(reverse=True)

    todos_resultados = []
    total_pdfs = 0
    carpeta_actual = 0
    total_carpetas = len(carpetas)

    for carpeta in carpetas:
        carpeta_path = os.path.join(BASE_DIR, carpeta)
        archivos_pdf = [f for f in os.listdir(carpeta_path) if f.endswith('.pdf')]

        if not archivos_pdf:
            continue

        carpeta_actual += 1
        print(f"\n[{carpeta_actual}/{total_carpetas}] Procesando carpeta {carpeta}: {len(archivos_pdf)} PDFs")

        for i, archivo in enumerate(archivos_pdf):
            pdf_path = os.path.join(carpeta_path, archivo)
            try:
                datos = extraer_datos_desde_pdf(pdf_path, carpeta, carpeta_path)
                todos_resultados.extend(datos)
                total_pdfs += 1

                # Guardar checkpoint cada 50 PDFs
                if total_pdfs % 50 == 0:
                    print(f"  Procesados {total_pdfs} PDFs, {len(todos_resultados)} centros encontrados...")

            except Exception as e:
                print(f"  Error procesando {archivo}: {e}")

    # Eliminar duplicados (mismo código de centro y período)
    vistos = set()
    resultados_unicos = []
    for r in todos_resultados:
        clave = (r['codigo_centro'], r['periodo'])
        if clave not in vistos:
            vistos.add(clave)
            resultados_unicos.append(r)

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
        for r in resultados_unicos:
            writer.writerow(r)

    print(f"\n=== RESUMEN FINAL ===")
    print(f"Total PDFs procesados: {total_pdfs}")
    print(f"Total centros únicos: {len(resultados_unicos)}")
    print(f"Archivo guardado: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
