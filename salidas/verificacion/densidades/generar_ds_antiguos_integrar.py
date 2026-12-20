#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convierte la extracción cruda histórica (ds_historicos_por_centro.csv) al
formato de integración pedido por el lead en COORDINACION_AGENTES.md:
columnas mínimas codigo_centro, periodo, peces_a_sembrar, peso_cosecha_kg,
biomasa_teorica_t, archivo_origen (más trazabilidad).

biomasa_teorica_t = peces_a_sembrar x peso_cosecha_kg / 1000 (misma definición
que usa capacidad_productiva_centros.csv del lead).

Entrada:  salidas/verificacion/densidades/ds_historicos_por_centro.csv
Salida:   salidas/verificacion/densidades/ds_antiguos_integrar.csv

Uso: ~/miniconda3/envs/r_env/bin/python generar_ds_antiguos_integrar.py
"""
import csv
import os

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
OUT = os.path.join(BASE, "salidas/verificacion/densidades")


def num(s):
    s = (s or "").strip()
    if not s:
        return None
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def main():
    src = os.path.join(OUT, "ds_historicos_por_centro.csv")
    filas = []
    with open(src, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            peces = num(r["peces_a_sembrar"])
            peso = num(r["peso_cosecha_kg"])
            biom = (peces * peso / 1000.0) if (peces is not None and peso) else None
            filas.append({
                "codigo_centro": r["codigo_centro"],
                "periodo": r["periodo"],
                "peces_a_sembrar": int(peces) if peces is not None else "",
                "peso_cosecha_kg": r["peso_cosecha_kg"],
                "biomasa_teorica_t": round(biom, 1) if biom is not None else "",
                "archivo_origen": r["archivo"],
                # trazabilidad adicional
                "it": r["it"],
                "fecha_informe": r["fecha_informe"],
                "acs": r["acs"],
                "especie": r["especie"],
                "titular": r["titular"],
                "formato": r["formato"],
                "metodo": r["metodo"],
                "carpeta": r["carpeta"],
                "n_max_por_jaula": r["n_max_por_jaula"],
            })

    out = os.path.join(OUT, "ds_antiguos_integrar.csv")
    cols = ["codigo_centro", "periodo", "peces_a_sembrar", "peso_cosecha_kg",
            "biomasa_teorica_t", "archivo_origen", "it", "fecha_informe", "acs",
            "especie", "titular", "formato", "metodo", "carpeta", "n_max_por_jaula"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(filas)

    centros = len({r["codigo_centro"] for r in filas})
    con_biom = sum(1 for r in filas if r["biomasa_teorica_t"] != "")
    print(f"Filas: {len(filas)} | centros únicos: {centros} | con biomasa: {con_biom}")
    print(f"Salida: {out}")


if __name__ == "__main__":
    main()