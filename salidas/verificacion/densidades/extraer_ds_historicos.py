#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extrae la tabla de centres de los informes técnicos de DENSIDAD de cultivo (DS)
históricos (2014-2024) en la carpeta local "densidades de siembra/" de objetivo_4.

Estrategia: clasificación por CONTENIDO (no por nombre de carpeta), porque la
estructura de carpetas es irregular. Un archivo se acepta solo si contiene una
tabla con encabezado "Código centro" y filas con códigos de 6 dígitos (lo que
descarta Observaciones, respuestas y PRS).

Formatos:
- .docx: python-docx, mapeo de columnas por encabezado.
- .doc: conversión previa con libreoffice (soffice --headless --convert-to docx).
- .pdf: PyMuPDF find_tables en las páginas que contienen códigos de centro;
  respaldo con pdftotext -layout y regex.

Salida: salidas/verificacion/densidades/ds_historicos_por_centro.csv
Log:    salidas/verificacion/densidades/log_ds_historicos.txt

Uso: ~/miniconda3/envs/r_env/bin/python extraer_ds_historicos.py
     (requiere python-docx; los .pdf usan PyMuPDF del python3 del sistema si
      fitz no está en el intérprete actual: se reintenta con /usr/bin/python3)
"""
import csv
import hashlib
import os
import re
import subprocess
import sys
import tempfile

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
SRC = os.path.join(BASE, "densidades de siembra")
OUT = os.path.join(BASE, "salidas/verificacion/densidades")
LOG = os.path.join(OUT, "log_ds_historicos.txt")
CONV = "/tmp/opencode/doc_conv"

COD6 = re.compile(r"^\d{6}$")
THOUS = re.compile(r"^\d{1,3}(?:\.\d{3})+$")


def log(msg):
    line = f"[{subprocess.run(['date','+%H:%M:%S'],capture_output=True,text=True).stdout.strip()}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def norm(s):
    s = (s or "").lower()
    for a, b in [("á","a"),("é","e"),("í","i"),("ó","o"),("ú","u"),("ñ","n")]:
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def meta_archivo(path, texto=None):
    """it, fecha_informe, acs, periodo desde nombre de archivo y/o texto."""
    base = os.path.basename(path)
    it = ""
    m = re.search(r"N[º°o.]?\s*(\d{3,4})\s*[-–/]", base)
    if m:
        it = m.group(1)
    fecha = ""
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{2,4})", base)
    if m:
        d, mo, y = m.groups()
        y = int(y)
        if y < 100:
            y += 2000
        fecha = f"{y:04d}-{int(mo):02d}-{int(d):02d}"
    acs = ""
    m = re.search(r"ACS[_\s-]*([0-9]{1,2}[A-Z]?(?:\s*-\s*[0-9])?)", base, re.I)
    if m:
        acs = re.sub(r"\s+", "", m.group(1))
    if not (it and fecha):
        t = (texto or "")[:3000]
        if not it:
            m = re.search(r"N[º°o.]?\s*(\d{3,4})\s*[-–/]\s*\d{2}\.\d{2}\.\d{2,4}", t)
            if m:
                it = m.group(1)
        if not fecha:
            m = re.search(r"(\d{2})\.(\d{2})\.(\d{2,4})", t)
            if m:
                d, mo, y = m.groups()
                y = int(y)
                if y < 100:
                    y += 2000
                fecha = f"{y:04d}-{int(mo):02d}-{int(d):02d}"
    periodo = fecha[:7] if fecha else ""
    if not periodo:
        # carpeta padre como último recurso (ddmmyyyy)
        m = re.match(r"(\d{2})(\d{2})(\d{4})", os.path.basename(os.path.dirname(path)))
        if m:
            periodo = f"{m.group(3)}-{m.group(2)}"
    return it, fecha, acs, periodo


def mapear_columnas(header_cells):
    """Índices de columnas por texto de encabezado; None si no es la tabla DS."""
    h = [norm(c) for c in header_cells]
    idx = {"cod": None, "titular": None, "especie": None, "peces": None,
           "peso": None, "nmax": None}
    for i, c in enumerate(h):
        if idx["cod"] is None and "cod" in c and "centro" in c:
            idx["cod"] = i
        if idx["titular"] is None and "titular" in c:
            idx["titular"] = i
        if idx["especie"] is None and "especie" in c:
            idx["especie"] = i
        if idx["peces"] is None and "peces" in c and ("sembrar" in c or "ingresar" in c):
            idx["peces"] = i
        if idx["peso"] is None and "peso" in c and "cosecha" in c:
            idx["peso"] = i
        if idx["nmax"] is None and ("máximo" in c or "maximo" in c) and "jaula" in c:
            idx["nmax"] = i
    if idx["cod"] is None or idx["peces"] is None:
        return None
    return idx


def parsear_tabla(filas, idx):
    """Filas (listas de celdas) -> registros con idx de columnas mapeado."""
    out = []
    for r in filas:
        cells = [(str(c).replace("\n", " ").strip() if c is not None else "") for c in r]
        if len(cells) <= idx["cod"]:
            continue
        if not COD6.match(cells[idx["cod"]].strip()):
            continue
        def get(k):
            i = idx[k]
            return cells[i] if (i is not None and i < len(cells)) else ""
        peces = get("peces")
        if not (THOUS.match(peces) or re.fullmatch(r"\d{5,9}", peces)):
            continue
        out.append({
            "codigo_centro": cells[idx["cod"]].strip(),
            "titular": get("titular"),
            "especie": get("especie"),
            "peces_a_sembrar": peces,
            "peso_cosecha_kg": get("peso"),
            "n_max_por_jaula": get("nmax"),
        })
    return out


def header_de(filas):
    """Une las primeras filas hasta hallar la que contiene 'código' + 'centro'."""
    for r in filas[:4]:
        cells = [(str(c) if c else "") for c in r]
        h = norm(" ".join(cells))
        if "cod" in h and "centro" in h:
            return mapear_columnas(cells), filas.index(r)
    return None, None


def de_docx(path):
    import docx
    d = docx.Document(path)
    registros = []
    for t in d.tables:
        filas = [[c.text for c in r.cells] for r in t.rows]
        if not filas:
            continue
        idx, hi = header_de(filas)
        if idx is None:
            continue
        regs = parsear_tabla(filas[hi + 1:], idx)
        if regs:
            registros.extend(regs)
    # dedupe intra-archivo
    seen = set()
    ded = []
    for r in registros:
        k = (r["codigo_centro"], r["especie"], r["peces_a_sembrar"])
        if k not in seen:
            seen.add(k)
            ded.append(r)
    return ded, ""


def de_pdf(path):
    try:
        import fitz
    except ImportError:
        fitz = None
    if fitz is None:
        return _de_pdf_pdftotext(path)
    doc = fitz.open(path)
    registros = []
    for pg in doc:
        txt = pg.get_text()
        if not re.search(r"\b1[01]\d{4}\b", txt):
            continue
        try:
            tabs = pg.find_tables().tables
        except Exception:
            tabs = []
        for t in tabs:
            filas = t.extract()
            if not filas:
                continue
            idx, hi = header_de(filas)
            if idx is None:
                continue
            regs = parsear_tabla(filas[hi + 1:], idx)
            if regs:
                registros.extend(regs)
    doc.close()
    if not registros:
        return _de_pdf_pdftotext(path)
    return _dedup(registros), ""


def _de_pdf_pdftotext(path):
    try:
        t = subprocess.run(["pdftotext", "-layout", path, "-"],
                           capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return [], ""
    registros = []
    # fila: código a 6 dígitos al inicio, luego texto; peces = primer THOUS;
    # peso = primer decimal con coma posterior
    for ln in t.split("\n"):
        m = re.match(r"^\s*(\d{6})\s+(.+)$", ln)
        if not m:
            continue
        cod, resto = m.group(1), m.group(2)
        th = re.search(r"\d{1,3}(?:\.\d{3})+", resto)
        if not th:
            continue
        peces = th.group(0)
        despues = resto[th.end():]
        pe = re.search(r"\d+,\d+", despues)
        peso = pe.group(0) if pe else ""
        esp = ""
        for e in ["Salmón coho", "Salmon coho", "Salmón del atlántico", "Salmon del atlantico",
                  "Trucha arcoíris", "Trucha arcoiris"]:
            if e.lower() in resto.lower():
                esp = e
                break
        registros.append({"codigo_centro": cod, "titular": "", "especie": esp,
                          "peces_a_sembrar": peces, "peso_cosecha_kg": peso,
                          "n_max_por_jaula": ""})
    return _dedup(registros), "pdftotext"


def _dedup(registros):
    seen = set()
    ded = []
    for r in registros:
        k = (r["codigo_centro"], r["especie"], r["peces_a_sembrar"])
        if k not in seen:
            seen.add(k)
            ded.append(r)
    return ded


def convertir_docs(docs):
    """Convierte .doc a .docx con libreoffice en lote; devuelve {ruta_doc: ruta_docx}."""
    if not docs:
        return {}
    os.makedirs(CONV, exist_ok=True)
    mapa = {}
    # lote de a 20 para no saturar soffice
    for i in range(0, len(docs), 20):
        lote = docs[i:i + 20]
        subprocess.run(["soffice", "--headless", "--convert-to", "docx",
                        "--outdir", CONV] + lote,
                       capture_output=True, timeout=600)
        for d in lote:
            cx = os.path.join(CONV, os.path.splitext(os.path.basename(d))[0] + ".docx")
            if os.path.exists(cx):
                mapa[d] = cx
    return mapa


def main():
    os.makedirs(OUT, exist_ok=True)
    archivos = []
    for root, dirs, files in os.walk(SRC):
        for fn in files:
            ext = os.path.splitext(fn)[1].lower()
            if ext in (".pdf", ".docx", ".doc"):
                u = fn.upper()
                if "OBSERVACION" in u or "RESPUESTA" in u:
                    continue
                archivos.append(os.path.join(root, fn))
    archivos.sort()
    log(f"Candidatos (sin Observaciones/Respuestas): {len(archivos)}")

    docs = [a for a in archivos if a.lower().endswith(".doc")]
    log(f"Convirtiendo {len(docs)} .doc con libreoffice...")
    mapa_doc = convertir_docs(docs)
    log(f"Convertidos: {len(mapa_doc)}")

    vistos_md5 = set()
    filas_out = []
    stats = {"pdf": 0, "docx": 0, "doc": 0, "sin_tabla": 0, "dup": 0, "error": 0}
    for n, path in enumerate(archivos, 1):
        ext = os.path.splitext(path)[1].lower()
        if ext == ".doc":
            path = mapa_doc.get(path)
            if not path:
                stats["error"] += 1
                continue
        try:
            h = md5(path)
            if h in vistos_md5:
                stats["dup"] += 1
                continue
            vistos_md5.add(h)
            if ext == ".pdf":
                regs, metodo = de_pdf(path)
                stats["pdf"] += 1
            else:
                regs, metodo = de_docx(path)
                stats["docx" if ext == ".docx" else "doc"] += 1
            if not regs:
                stats["sin_tabla"] += 1
                continue
            it, fecha, acs, periodo = meta_archivo(path)
            carp = os.path.relpath(os.path.dirname(path), SRC)
            for r in regs:
                filas_out.append({
                    "periodo": periodo, "it": it, "fecha_informe": fecha,
                    "acs": acs, "formato": ext.lstrip("."), "metodo": metodo or "tablas",
                    "carpeta": carp, "archivo": os.path.basename(path),
                    **r,
                })
        except Exception as e:
            stats["error"] += 1
            log(f"ERROR {os.path.basename(path)}: {type(e).__name__}: {e}")
        if n % 50 == 0:
            log(f"progreso {n}/{len(archivos)} | filas: {len(filas_out)} | stats: {stats}")

    cols = ["periodo", "it", "fecha_informe", "acs", "formato", "metodo", "carpeta",
            "archivo", "codigo_centro", "titular", "especie", "peces_a_sembrar",
            "peso_cosecha_kg", "n_max_por_jaula"]
    out = os.path.join(OUT, "ds_historicos_por_centro.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(filas_out)
    centros = len({r["codigo_centro"] for r in filas_out})
    periodos = sorted({r["periodo"] for r in filas_out if r["periodo"]})
    log(f"FIN. Filas: {len(filas_out)} | centros únicos: {centros} | periodos: {periodos}")
    log(f"stats: {stats}")
    log(f"Salida: {out}")


if __name__ == "__main__":
    main()