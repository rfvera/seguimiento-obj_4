#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Descarga el listado oficial de concesiones de acuicultura de SUBPESCA
(página "Información de concesiones de acuicultura", trámite 128445),
lo persiste en este directorio y extrae el subconjunto de salmón/trucha.

Fuente (verificada 20-dic-2026):
https://www.subpesca.cl/portal/tramites/Otros-tramites/Servicios-de-informacion/128445:Informacion-de-concesiones-de-acuicultura
El enlace del xls es relativo; se resuelve contra el <base href> de la página
(/portal/619/w3-article-128445.html), de modo que la URL final es
https://www.subpesca.cl/portal/619/articles-128445_lista.xlsx?ts=<cachebuster>.

Salidas:
- concesiones_subpesca_<fecha>.xlsx        (listado oficial crudo, solo lectura)
- concesiones_salmon_nov2026.csv           (subconjunto salmón/trucha)
- cruce_maestro_oficial.csv                (cruce con centros_salmon_acs_zona.csv)
- log_concesiones.txt                      (log)

Uso: ~/miniconda3/envs/r_env/bin/python descargar_concesiones_subpesca.py
"""
import csv
import os
import re
import sys
import time
import urllib.request

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
OUT = os.path.join(BASE, "salidas/verificacion/concesiones_oficiales")
PAGINA = ("https://www.subpesca.cl/portal/tramites/Otros-tramites/"
          "Servicios-de-informacion/128445:Informacion-de-concesiones-de-acuicultura")
UA = "Mozilla/5.0 (X11; Linux x86_64) IFOP-objetivo4/1.0"


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "log_concesiones.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def main():
    os.makedirs(OUT, exist_ok=True)
    log("Descargando página de SUBPESCA (trámite 128445)...")
    html = get(PAGINA).decode("utf-8", errors="replace")

    m_base = re.search(r'<base\s+href="([^"]+)"', html)
    if not m_base:
        log("ERROR: no se encontró <base href>; la página cambió.")
        sys.exit(1)
    base = m_base.group(1)
    log(f"base href: {base}")

    m_xls = re.search(r'href="([^"]*articles-\d+_lista\.xlsx[^"]*)"', html)
    if not m_xls:
        log("ERROR: no se encontró el enlace al xls.")
        sys.exit(1)
    href = m_xls.group(1)
    from urllib.parse import urljoin
    url_xls = urljoin("https://www.subpesca.cl" + base, href)
    log(f"URL xls: {url_xls}")

    data = get(url_xls)
    fecha = time.strftime("%Y-%m")
    path_xlsx = os.path.join(OUT, f"concesiones_subpesca_{fecha}.xlsx")
    with open(path_xlsx, "wb") as f:
        f.write(data)
    log(f"XLSX guardado: {path_xlsx} ({len(data)} bytes)")

    # extraer subconjunto salmón/trucha y cruzar con el maestro
    import pandas as pd
    df = pd.read_excel(path_xlsx, sheet_name=0, dtype=str)
    log(f"Filas del listado oficial: {len(df)}")
    cols = list(df.columns)
    log(f"Columnas: {cols}")

    esp = df["Especies PT"].fillna("")
    mask_salmon = esp.str.contains("SALMON|TRUCHA", case=False, regex=True)
    df_sal = df[mask_salmon].copy()
    log(f"Concesiones con salmón/trucha en Especies PT: {len(df_sal)}")

    path_csv = os.path.join(OUT, "concesiones_salmon_nov2026.csv")
    df_sal.to_csv(path_csv, index=False, encoding="utf-8")
    log(f"CSV salmón guardado: {path_csv}")

    # cruce con maestro de centros
    path_maestro = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
    maestro = {}
    with open(path_maestro, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            maestro[r["codigo_centro"].strip()] = r

    of_codes = set(df["Código Centro"].str.strip())
    n_inter = sum(1 for c in maestro if c in of_codes)
    faltan = sorted(set(maestro) - of_codes)
    log(f"Maestro: {len(maestro)} códigos; presentes en listado oficial: {n_inter}; "
        f"faltantes: {len(faltan)}")
    if faltan:
        log("Faltantes: " + ", ".join(faltan))

    # CSV de cruce enriquecido: datos oficiales por código del maestro
    df_idx = df.set_index(df["Código Centro"].str.strip())
    path_cruce = os.path.join(OUT, "cruce_maestro_oficial.csv")
    campos = ["codigo_centro", "zona_mf", "acs", "titular", "comuna",
              "oficial_titular", "oficial_region", "oficial_comuna",
              "oficial_res_ssp", "fecha_res_ssp", "resultado_res_ssp",
              "especies_pt", "en_oficial"]
    with open(path_cruce, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(campos)
        for cod, c in maestro.items():
            if cod in df_idx.index:
                row = df_idx.loc[cod]
                if isinstance(row, pd.DataFrame):
                    row = row.iloc[0]
                w.writerow([
                    cod, c.get("zona_mf", ""), c.get("acs", ""),
                    c.get("titular", ""), c.get("comuna", ""),
                    row.get("Titular", ""), row.get("Región", ""),
                    row.get("Comuna", ""), row.get("N° Res. SSP", ""),
                    row.get("Fecha Res. SSP", ""), row.get("Resultado Res. SSP", ""),
                    row.get("Especies PT", ""), "si",
                ])
            else:
                w.writerow([cod, c.get("zona_mf", ""), c.get("acs", ""),
                            c.get("titular", ""), c.get("comuna", ""),
                            "", "", "", "", "", "", "", "no"])
    log(f"Cruce guardado: {path_cruce}")


if __name__ == "__main__":
    main()