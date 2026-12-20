#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Descarga secuencial y extracción de producción (autorizada + real por ciclo)
desde SNIFA para los centros del catastro que aún no tienen datos.

Base de centros: cruce_centros_snifa.csv (1.171 centros con ficha_id, vía
catastro RNA -> UnidadFiscalizable/Ficha/{id}). Se excluyen los centros ya
extraídos en produccion_secuencial.csv e integracion_smith_a_lead.csv.

Por centro:
1. GET /UnidadFiscalizable/Ficha/{ficha_id} -> enlaces /Fiscalizacion/Ficha/{id}
   (se toman hasta 4, los últimos de la lista).
2. GET cada ficha de fiscalización -> enlaces /General/Descargar/{id}.
3. GET del PDF (con pacing y backoff). Si 429 tras 2 reintentos con espera,
   se detiene la corrida con estado "cuota_agotada" (reanudable).
4. Extracción: producción autorizada (ton), tabla de ciclos (límite, cosecha,
   mortalidad, producción, superación), RNA, nombre, RCA citada.

Salidas (incrementales, reanudables):
- snifa_v2_produccion.csv   (una fila por centro x ciclo)
- snifa_v2_log.csv          (codigo_centro, estado, detalle)
- pdfs_v2/                  (PDFs crudos, nombre snifa_{id_descarga}.pdf)
- log_snifa_v2.txt

Uso: python3 descargar_y_extraer_secuencial_v2.py   (python3 del sistema: fitz)
"""
import csv
import html
import os
import re
import sys
import time
import urllib.request
import urllib.error

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
SN = os.path.join(BASE, "salidas/verificacion/snifa")
PDF_DIR = os.path.join(SN, "pdfs_v2")
OUT_PROD = os.path.join(SN, "snifa_v2_produccion.csv")
OUT_LOG = os.path.join(SN, "snifa_v2_log.csv")
OUT_LOGTXT = os.path.join(SN, "log_snifa_v2.txt")
UA = "Mozilla/5.0 (X11; Linux x86_64) IFOP-objetivo4/1.0"

PAUSA = 3.0          # segundos entre peticiones
PAUSA_429 = 120.0    # espera tras 429
REINTENTOS_429 = 2

pat_aut = re.compile(r"producci[oó]n autorizada para el CES es de\s*([\d.,]+)\s*toneladas", re.I)
pat_rca_num = re.compile(r"RCA\s+(\d{1,4}/\d{4}-[A-ZIVX]+)")
pat_rna = re.compile(r"RNA\s*(\d+)")
pat_nombre = re.compile(r"CES\s+([A-ZÁÉÍÓÚÜÑ0-9\s]+?)\s*\(RNA")
pat_fecha = re.compile(r"\d{2}/\d{2}/\d{4}")
pat_num6 = re.compile(r"^\s*[\d.,]+\s+[\d.,]+\s+[\d.,]+\s+[\d.,]+\s+[\d.,]+\s+[\d.,]+\s*$")


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(OUT_LOGTXT, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def limpiar(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def get(url, binario=False):
    """GET con manejo de 429. Devuelve (bytes, status)."""
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Referer": "https://snifa.sma.gob.cl/"})
    for intento in range(REINTENTOS_429 + 1):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return (r.read() if binario else r.read().decode("utf-8", "replace")), r.status
        except urllib.error.HTTPError as e:
            if e.code == 429:
                if intento < REINTENTOS_429:
                    log(f"429 en {url}; esperando {PAUSA_429:.0f}s (intento {intento+1})")
                    time.sleep(PAUSA_429)
                    continue
                return None, 429
            return None, e.code
        except Exception as e:
            log(f"error {type(e).__name__} en {url}: {e}")
            time.sleep(PAUSA)
            continue
    return None, 0


def num(s):
    try:
        return float(s.replace(".", "").replace(",", "."))
    except Exception:
        return None


def pdf_text(path):
    try:
        import fitz
        doc = fitz.open(path)
        return "\n".join(p.get_text() for p in doc)
    except Exception:
        import subprocess
        try:
            return subprocess.run(["pdftotext", "-layout", path, "-"],
                                  capture_output=True, text=True, timeout=60).stdout
        except Exception:
            return ""


def extraer(pdf_path):
    """Devuelve lista de filas por ciclo (o fila única sin tabla)."""
    t = pdf_text(pdf_path)
    if len(t.strip()) < 200:
        return []
    m_aut = pat_aut.search(t)
    m_rna = pat_rna.search(t)
    m_nom = pat_nombre.search(t)
    m_rca = pat_rca_num.search(t)
    rna = m_rna.group(1) if m_rna else ""
    nombre = m_nom.group(1).strip() if m_nom else ""
    prod_aut = num(m_aut.group(1)) if m_aut else None
    rca = m_rca.group(1) if m_rca else ""
    if prod_aut is None and not rna:
        return []
    lineas = t.split("\n")
    fechas, nums = [], []
    for ln in lineas:
        if pat_num6.match(ln):
            partes = ln.split()
            if len(partes) == 6:
                nums.append(partes)
        f = pat_fecha.findall(ln)
        if f:
            fechas.extend(f)
    n = min(len(nums), len(fechas) // 2)
    filas = []
    base = dict(rna=rna, nombre_centro=nombre, prod_autorizada_t=prod_aut, rca=rca)
    if n == 0:
        filas.append({**base, "ciclo_inicio": "", "ciclo_fin": "",
                      "limite_t": "", "cosecha_t": "", "mortalidad_t": "",
                      "produccion_t": "", "superacion_t": "", "superacion_pct": ""})
        return filas
    for i in range(n):
        lim, cos, mor, prod, sup_t, sup_p = [num(x) for x in nums[i]]
        filas.append({**base, "ciclo_inicio": fechas[2 * i], "ciclo_fin": fechas[2 * i + 1],
                      "limite_t": lim, "cosecha_t": cos, "mortalidad_t": mor,
                      "produccion_t": prod, "superacion_t": sup_t, "superacion_pct": sup_p})
    return filas


def maestro():
    z = {}
    with open(os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv"),
              encoding="utf-8") as f:
        for r in csv.DictReader(f):
            z[r["codigo_centro"].strip()] = (r.get("zona_mf", ""), r.get("titular", ""))
    return z


def ya_procesados():
    hechos = set()
    for path in [os.path.join(SN, "produccion_secuencial.csv"),
                 os.path.join(SN, "integracion_smith_a_lead.csv"),
                 OUT_PROD]:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    v = (r.get("rna") or r.get("codigo_centro") or "").strip()
                    if v:
                        hechos.add(v)
    if os.path.exists(OUT_LOG):
        with open(OUT_LOG, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("estado") != "cuota_agotada":
                    hechos.add(r["codigo_centro"])
    return hechos


def main():
    os.makedirs(PDF_DIR, exist_ok=True)
    zonas = maestro()
    hechos = ya_procesados()
    log(f"Centros ya procesados: {len(hechos)}")

    centros = []
    with open(os.path.join(SN, "cruce_centros_snifa.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["encontrado_en_snifa"] == "si" and r["codigo_centro"] not in hechos:
                centros.append(r)
    # priorizar zonas de macrofauna
    centros.sort(key=lambda r: (0 if r.get("zona_mf") else 1, r["codigo_centro"]))
    log(f"Centros pendientes: {len(centros)}")

    campos_prod = ["codigo_centro", "rna", "nombre_centro", "zona_mf", "titular",
                   "prod_autorizada_t", "ciclo_inicio", "ciclo_fin", "limite_t",
                   "cosecha_t", "mortalidad_t", "produccion_t", "superacion_t",
                   "superacion_pct", "rca", "archivo_pdf"]
    campos_log = ["codigo_centro", "ficha_id", "estado", "detalle"]
    nuevo_prod = not os.path.exists(OUT_PROD) or os.path.getsize(OUT_PROD) == 0
    nuevo_log = not os.path.exists(OUT_LOG) or os.path.getsize(OUT_LOG) == 0

    cuota = False
    n_ok = n_otro = n_sin = 0
    for i, c in enumerate(centros, 1):
        if cuota:
            break
        cod = c["codigo_centro"]
        ficha = c["ficha_id"]
        zona, titular = zonas.get(cod, ("", ""))
        log(f"[{i}/{len(centros)}] {cod} ficha={ficha} zona={zona or '-'}")
        t, st = get(f"https://snifa.sma.gob.cl/UnidadFiscalizable/Ficha/{ficha}")
        if st == 429:
            cuota = True
            break
        if st != 200 or not t:
            with open(OUT_LOG, "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=campos_log)
                if nuevo_log:
                    w.writeheader(); nuevo_log = False
                w.writerow({"codigo_centro": cod, "ficha_id": ficha,
                            "estado": "ficha_error", "detalle": f"http_{st}"})
            continue
        time.sleep(PAUSA)
        fiscs = list(dict.fromkeys(re.findall(r"/Fiscalizacion/Ficha/(\d+)", t)))[-4:]
        if not fiscs:
            with open(OUT_LOG, "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=campos_log)
                if nuevo_log:
                    w.writeheader(); nuevo_log = False
                w.writerow({"codigo_centro": cod, "ficha_id": ficha,
                            "estado": "sin_fiscalizaciones", "detalle": ""})
            n_sin += 1
            continue
        encontrado = False
        for fid in fiscs:
            if cuota:
                break
            time.sleep(PAUSA)
            tf, stf = get(f"https://snifa.sma.gob.cl/Fiscalizacion/Ficha/{fid}")
            if stf == 429:
                cuota = True
                break
            if stf != 200 or not tf:
                continue
            descs = list(dict.fromkeys(re.findall(r"/General/Descargar/(\d+)", tf)))[:2]
            for d in descs:
                if cuota:
                    break
                time.sleep(PAUSA)
                pdf_path = os.path.join(PDF_DIR, f"snifa_{d}.pdf")
                if not os.path.exists(pdf_path):
                    content, std = get(f"https://snifa.sma.gob.cl/General/Descargar/{d}",
                                       binario=True)
                    if std == 429:
                        cuota = True
                        break
                    if std != 200 or not content or len(content) < 5000:
                        continue
                    with open(pdf_path, "wb") as f:
                        f.write(content)
                filas = extraer(pdf_path)
                if filas:
                    with open(OUT_PROD, "a", newline="", encoding="utf-8") as f:
                        w = csv.DictWriter(f, fieldnames=campos_prod)
                        if nuevo_prod:
                            w.writeheader(); nuevo_prod = False
                        for fr in filas:
                            w.writerow({"codigo_centro": cod, "rna": fr["rna"],
                                        "nombre_centro": fr["nombre_centro"],
                                        "zona_mf": zona, "titular": titular,
                                        "prod_autorizada_t": fr["prod_autorizada_t"],
                                        "ciclo_inicio": fr["ciclo_inicio"],
                                        "ciclo_fin": fr["ciclo_fin"],
                                        "limite_t": fr["limite_t"],
                                        "cosecha_t": fr["cosecha_t"],
                                        "mortalidad_t": fr["mortalidad_t"],
                                        "produccion_t": fr["produccion_t"],
                                        "superacion_t": fr["superacion_t"],
                                        "superacion_pct": fr["superacion_pct"],
                                        "rca": fr["rca"], "archivo_pdf": pdf_path})
                    encontrado = True
                    n_ok += 1
                else:
                    n_otro += 1
            if encontrado:
                break
        with open(OUT_LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=campos_log)
            if nuevo_log:
                w.writeheader(); nuevo_log = False
            w.writerow({"codigo_centro": cod, "ficha_id": ficha,
                        "estado": "exito" if encontrado else "sin_produccion",
                        "detalle": f"fiscs={len(fiscs)}"})
        log(f"  -> {'exito' if encontrado else 'sin_produccion'} "
            f"(acum ok={n_ok} otro={n_otro} sin={n_sin})")

    if cuota:
        log("CUOTA AGOTADA (429). Corrida detenida; reanudar más tarde (reanudable).")
        with open(OUT_LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=campos_log)
            if nuevo_log:
                w.writeheader()
            w.writerow({"codigo_centro": "FIN", "ficha_id": "",
                        "estado": "cuota_agotada", "detalle": time.strftime("%Y-%m-%d %H:%M")})
    log(f"FIN corrida. ok={n_ok} otro_tipo={n_otro} sin={n_sin} cuota={cuota}")


if __name__ == "__main__":
    main()