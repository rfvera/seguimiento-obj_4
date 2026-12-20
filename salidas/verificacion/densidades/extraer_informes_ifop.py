#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extrae cifras autorizadas de los IT_DAC de densidades (DS) y PRS (IFOP).

Salida: /tmp/opencode/dens_out/{ds_por_centro,ds_por_acs,prs_por_empresa}.csv
"""
import fitz
import re
import glob
import os
import csv

BASE = "/home/rfvera/Documentos/IFOP/densidades de siembra"
REPO = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
OUT = os.path.join(REPO, "salidas/verificacion/densidades")
os.makedirs(OUT, exist_ok=True)

PERIODO = {"12112025": "2025-11", "11052026": "2026-05", "22102026": "2026-10"}
THOUS = re.compile(r"^\d{1,3}(?:\.\d{3})+$")


def periodo(path):
    for k, v in PERIODO.items():
        if "/" + k + "/" in path:
            return v
    return "?"


def pdf_text(path):
    doc = fitz.open(path)
    return "\n".join(p.get_text() for p in doc), doc


def find_pdfs():
    pats = ["*IT_DAC*.pdf", "Informe Técnico N°*.pdf", "Informe Técnico PRS*.pdf"]
    files = set()
    for p in pats:
        for f in glob.glob(os.path.join(BASE, "**", p), recursive=True):
            files.add(f)
    files = [f for f in files if "Observaciones" not in os.path.basename(f)]
    return sorted(files)


def classify(txt):
    head = txt[:4000]
    if re.search(r"PORCENTAJE DE REDUCCI[ÓO]N DE\s+SIEMBRA", head, re.I):
        return "PRS"
    if re.search(r"ESTABLECIMIENTO DE\s+DENSIDADES DE CULTIVO", head, re.I):
        return "DS"
    return "?"


def meta(txt):
    m = re.search(r"INFORME T[ÉE]CNICO\s*\(D\.AC\)\s*N[º°]\s*(\d+)\s*/\s*([0-9.]{6,12})", txt[:1500])
    it = m.group(1) if m else ""
    fecha = m.group(2) if m else ""
    tit = re.search(r"(?:TITULAR|GRUPO CONTROLADOR):\s*([^\n]+)", txt[:2500])
    titular = tit.group(1).strip() if tit else ""
    acs = re.search(r"SALM[ÓO]NIDOS\s+([0-9A-Za-z\-]+)\s*$", txt[:2500], re.I | re.M)
    return it, fecha, titular, (acs.group(1) if acs else "")


def _row_peces_pos(cells):
    """(valor_peces, indice) del primer numero con separador de miles en la fila."""
    start = 3 if len(cells) > 3 else 1
    for idx in range(start, len(cells)):
        c = cells[idx]
        if THOUS.match(c):
            return c, idx
    for idx in range(start, len(cells)):
        c = cells[idx]
        if re.fullmatch(r"\d{6,8}", c) and int(c) >= 100000:
            return c, idx
    return "", -1


def _row_peso(cells, peces_idx):
    """Primer decimal con coma (peso de cosecha, kg) despues de la columna peces."""
    for c in cells[peces_idx + 1:]:
        if re.fullmatch(r"\d+,\d+", c):
            return c
    return ""


def ds_centros(doc):
    """Filas de Tablas 14/15 (seccion 3.8 a 3.9.2): codigo, peces, peso, especie."""
    pages = list(doc)
    n = len(pages)
    start = None
    end = n
    for i, page in enumerate(pages):
        if re.search(r"3\.8\.?\s+FIJACI[ÓO]N", page.get_text()):
            start = i
    if start is None:
        return {}
    for i in range(start + 1, n):
        if re.search(r"3\.9\.2", pages[i].get_text()):
            end = i
            break
    rows = {}
    for j in range(start, end):
        try:
            tabs = pages[j].find_tables().tables
        except Exception:
            tabs = []
        for tab in tabs:
            ext = tab.extract()
            if not ext or len(ext[0]) < 4:
                continue
            for r in ext:
                cells = [(str(c).replace("\n", " ").strip() if c else "") for c in r]
                if not cells or not re.fullmatch(r"\d{6}", cells[0]):
                    continue
                p, pidx = _row_peces_pos(cells)
                if p and cells[0] not in rows:
                    peso = _row_peso(cells, pidx)
                    especie = cells[2] if len(cells) > 2 else ""
                    rows[cells[0]] = dict(peces=p, peso_kg=peso, especie=especie)
    return rows


def ds_acs_meta(txt):
    out = {}
    m = re.search(r"puntaje de clasificaci[óo]n de bioseguridad de\s*(-?\s*[0-9.,]+)\s*puntos", txt, re.I)
    if m:
        out["score"] = re.sub(r"\s+", "", m.group(1))
    m1 = re.search(r"nivel de bioseguridad[^A-Za-z0-9]{0,4}\s*(alt[ao]|baj[ao]\s*\d)", txt, re.I)
    if m1:
        out["clasificacion"] = " ".join(m1.group(1).split()).capitalize()
    m2 = re.search(r"densidad de cultivo para la especie\s+([^.]{0,400}?)\s*es\s+de\s*([0-9.,]+)\s*Kg/m3([^.]{0,200})", txt, re.I)
    if m2:
        out["densidad_txt"] = (m2.group(0)[:300]).replace("\n", " ")
    m3 = re.search(r"ESPECIE\s+DENSIDAD(.{0,200})", txt, re.I | re.S)
    if m3:
        out["tabla_densidad"] = " ".join(m3.group(1).split())[:200]
    return out


def _parse_int(s):
    return re.sub(r"[^\d]", "", s or "")


def _norm_pct(s):
    s = (s or "").replace("\n", " ").strip()
    s = re.sub(r"\s+", "", s)
    if s and not s.endswith("%") and re.fullmatch(r"[+\-]?\d+,\d+", s):
        s += "%"
    return s


def _prs_tables(doc):
    """Tablas de determinacion del porcentaje de reduccion en la seccion 6."""
    pages = list(doc)
    peces_page = None
    for i, pg in enumerate(pages):
        t = " ".join(pg.get_text().split())
        if "peces máximo a sembrar" in t or "peces maximo a sembrar" in t:
            peces_page = i
    if peces_page is None:
        return []
    start_page = None
    for i in range(0, peces_page + 1):
        t = " ".join(pages[i].get_text().split())
        if re.search(r"PROPUESTA\s+PORCENTAJE\s+REDUCCI[ÓO]N?\s+DE\s+SIEMBRA", t, re.I) and \
           re.search(r"art[íi]culo\s+60", t, re.I):
            start_page = i
    if start_page is None:
        for i in range(0, peces_page + 1):
            t = " ".join(pages[i].get_text().split())
            if re.search(r"PROPUESTA\s+PORCENTAJE\s+REDUCCI[ÓO]N?\s+DE\s+SIEMBRA", t, re.I):
                start_page = i
    if start_page is None:
        return []
    out = []
    for i in range(start_page, peces_page + 1):
        pg = pages[i]
        try:
            tabs = pg.find_tables().tables
        except Exception:
            tabs = []
        for tab in tabs:
            ext = tab.extract()
            if not ext:
                continue
            flat_hdr = " ".join(" ".join(str(c) for c in r if c) for r in ext[:4]).lower()
            if "reducción" not in flat_hdr and "reduccion" not in flat_hdr:
                continue
            if "abastecimiento corregido" not in flat_hdr and "propuesta guardada" not in flat_hdr and "∑" not in flat_hdr:
                continue
            # fila de datos: primera con numero con separador de miles
            data_i = None
            for ri, r in enumerate(ext):
                cells = [(str(c).replace("\n", " ").strip() if c else "") for c in r]
                if any(THOUS.match(c) for c in cells):
                    data_i = ri
                    break
            if data_i is None:
                continue
            hdr_rows = ext[:data_i]
            data = [(str(c).replace("\n", " ").strip() if c else "") for c in ext[data_i]]
            # columna del porcentaje de reduccion
            col = None
            for ri, r in enumerate(hdr_rows):
                for ci, c in enumerate(r):
                    cc = (str(c) if c else "").lower()
                    if "reducción" in cc or "reduccion" in cc:
                        col = ci
                        break
                if col is not None:
                    break
            pct = data[col] if (col is not None and col < len(data)) else ""
            if not re.search(r"\d", pct or ""):
                # fallback: ultima celda con porcentaje o decimal con signo
                cand = [c for c in data if re.search(r"\d+,\d+", c)]
                pct = cand[-1] if cand else ""
            base = next((c for c in data if THOUS.match(c)), "")
            out.append({"pct": _norm_pct(pct), "base": base})
    return out


def prs_extract(txt, doc=None):
    out = {"etapa": "", "pct_prs": "", "n_peces_max_sembrar": "", "per_acs": [],
           "pct_etapa1": "", "pct_etapa2": "", "base_etapa1": "", "base_etapa2": "",
           "etapas_en_doc": "", "validacion_aritmetica": "", "signo_inferido": ""}
    pos_peces = txt.rfind("peces máximo a sembrar")
    if pos_peces < 0:
        pos_peces = txt.rfind("peces maximo a sembrar")
    if pos_peces < 0:
        return out
    # inicio de seccion 6: ultima aparicion del titulo antes de peces
    heads = [m.start() for m in re.finditer(r"PROPUESTA\s+PORCENTAJE\s+REDUCCI[ÓO]N?\s+DE\s+SIEMBRA", txt[:pos_peces], re.I)]
    head = heads[-1] if heads else max(0, pos_peces - 4000)
    sec = txt[head:pos_peces + 400]
    # tablas de determinacion del porcentaje (texto)
    blocks = re.findall(
        r"Tabla\s*N[°º]\s*\d+\s*:?\s*Determinaci[óo]n del porcentaje(.{0,2500}?)(?=Tabla\s*N[°º]\s*\d+\s*:?\s*[A-ZÁÉÍÓÚÑ]|$)",
        sec, re.S)
    etapas_txt = []
    for b in blocks:
        em = re.search(r"Etapa\s*([12])", b[:400])
        etapas_txt.append(em.group(1) if em else "")
    # tabla por coordenadas (mas robusta)
    tabs = _prs_tables(doc) if doc is not None else []
    etapas = []
    if tabs and len(tabs) == len(blocks):
        for et, tb in zip(etapas_txt, tabs):
            etapas.append((et, tb["pct"], tb["base"]))
    else:
        for b, et in zip(blocks, etapas_txt):
            pcts = list(re.finditer(r"([+\-]?)\s*(\d{1,2}(?:,\d+)?)\s*%", b))
            pct = ""
            if pcts:
                m = pcts[-1]
                sign = m.group(1)
                if not sign:
                    pre = b[max(0, m.start() - 4):m.start()]
                    if "-" in pre:
                        sign = "-"
                    elif "+" in pre:
                        sign = "+"
                pct = f"{sign}{m.group(2)}%"
            nm = re.search(r"\d{1,3}(?:\.\d{3})+", b)
            base = nm.group(0) if nm else ""
            etapas.append((et, pct, base))
    for et, pct, base in etapas:
        if et in ("1", "2"):
            out[f"pct_etapa{et}"] = pct
            out[f"base_etapa{et}"] = base
    if etapas:
        et, pct, base = etapas[-1]
        out["etapa"] = et
        out["pct_prs"] = pct
        out["etapas_en_doc"] = ";".join(e for e, _, _ in etapas)
    # peces maximo a sembrar (misma linea o linea siguiente; unir espacios internos)
    tail = txt[pos_peces:pos_peces + 400]
    lines = tail.splitlines()
    joined = ""
    for li, ln in enumerate(lines):
        if "peces máximo a sembrar" in ln or "peces maximo a sembrar" in ln:
            after = re.split(r"sembrar", ln, maxsplit=1)[-1]
            cand = after.strip()
            if not re.search(r"\d", cand):
                for l2 in lines[li + 1:li + 4]:
                    if l2.strip():
                        cand = l2.strip()
                        break
            joined = cand
            break
    if joined:
        out["n_peces_max_sembrar"] = _parse_int(joined)
    # inferencia de signo y validacion aritmetica cuando el porcentaje no trae signo
    try:
        total = float(out["n_peces_max_sembrar"]) if out["n_peces_max_sembrar"] else None
        stage_vals = []
        for et, pct, base in etapas:
            if not base:
                continue
            bn = float(base.replace(".", "").replace(",", "."))
            ps = (pct or "").replace("%", "").replace(",", ".")
            try:
                pv = float(ps)
            except Exception:
                pv = None
            stage_vals.append((et, bn, pv, pct))
        if total is not None and stage_vals:
            # pct sin signo explicitado en el ultimo tramo
            last_et, last_b, last_v, last_s = stage_vals[-1]
            if last_v is not None and not (last_s or "").startswith(("+", "-")):
                # probar ambos signos y ver cual reproduce el total
                best = None
                for sg in (1, -1):
                    pred = 0.0
                    for k, (et, bn, pv, ps) in enumerate(stage_vals):
                        v = pv if pv is not None else 0.0
                        unsigned = not (ps or "").startswith(("+", "-"))
                        if k == len(stage_vals) - 1 and unsigned:
                            pred += bn * (1 + sg * abs(v) / 100.0)
                        else:
                            pred += bn * (1 + v / 100.0)
                    err = abs(pred - total)
                    if best is None or err < best[0]:
                        best = (err, sg, pred)
                err, sg, pred = best
                templ = last_s.replace("%", "").replace(",", ".")
                try:
                    base_val = abs(float(templ))
                    new_s = ("+" if sg > 0 else "-") + f"{base_val:.2f}".replace(".", ",") + "%"
                    out["pct_prs"] = new_s
                    out["pct_etapa" + last_et] = new_s
                    out["signo_inferido"] = "+" if sg > 0 else "-"
                    out["validacion_aritmetica"] = "si" if err <= 10 else "no"
                except Exception:
                    pass
    except Exception:
        pass
    # limite por ACS
    tail = txt[pos_peces:pos_peces + 6000]
    lm = re.search(r"l[íi]mite de peces a sembrar por ACS(.{0,3000})", tail, re.I | re.S)
    if lm:
        blk = lm.group(1)
        k = blk.find("Tabla")
        if k > 0:
            blk = blk[:k]
        k = blk.find("En atención")
        if k > 0:
            blk = blk[:k]
        for mm in re.finditer(r"(?:^|\s)(\d{1,2}[A-Z]?(?:\s*-\s*\d)?)\s+(\d{1,3}(?:\.\d{3})+)\b", blk):
            acs = re.sub(r"\s+", "", mm.group(1))
            out["per_acs"].append((acs, _parse_int(mm.group(2))))
        # dedupe conservando orden
        seen = set()
        ded = []
        for a, n in out["per_acs"]:
            if a not in seen:
                seen.add(a)
                ded.append((a, n))
        out["per_acs"] = ded
    return out


def main():
    files = find_pdfs()
    print("PDFs:", len(files))
    ds_centro_rows = []
    ds_acs_rows = []
    prs_rows = []
    for path in files:
        txt, doc = pdf_text(path)
        tp = classify(txt)
        it, fecha, titular, acs = meta(txt)
        per = periodo(path)
        base = os.path.basename(path)
        if not acs:
            ma = re.search(r"ACS[_ -]+([0-9A-Za-z]+(?:-[0-9])?)", base)
            if ma:
                acs = ma.group(1)
        if tp == "DS":
            cm = ds_acs_meta(txt)
            rows = ds_centros(doc)
            ds_acs_rows.append(dict(periodo=per, it=it, fecha=fecha, acs=acs, archivo=base,
                                    n_centros=len(rows), score=cm.get("score", ""),
                                    clasificacion=cm.get("clasificacion", ""),
                                    densidad_txt=cm.get("densidad_txt", ""),
                                    tabla_densidad=cm.get("tabla_densidad", "")))
            for code, info in rows.items():
                ds_centro_rows.append(dict(periodo=per, it=it, fecha=fecha, acs=acs,
                                           codigo_centro=code, peces_a_sembrar=info["peces"],
                                           peso_cosecha_kg=info["peso_kg"],
                                           especie=info["especie"], archivo=base))
        elif tp == "PRS":
            h = prs_extract(txt, doc)
            prs_rows.append(dict(periodo=per, it=it, fecha=fecha, titular=titular,
                                 etapa=h["etapa"], pct_prs=h["pct_prs"],
                                 n_peces_max_sembrar=h["n_peces_max_sembrar"],
                                 n_acs_limite=len(h["per_acs"]),
                                 per_acs="; ".join(f"{a}:{n}" for a, n in h["per_acs"]),
                                 etapas_en_doc=h["etapas_en_doc"],
                                 pct_etapa1=h["pct_etapa1"], base_etapa1=h["base_etapa1"],
                                 pct_etapa2=h["pct_etapa2"], base_etapa2=h["base_etapa2"],
                                 signo_inferido=h["signo_inferido"],
                                 validacion_aritmetica=h["validacion_aritmetica"],
                                 archivo=base))
        else:
            print("NO CLASIFICADO:", base)

    def write(name, rows, cols):
        with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({c: r.get(c, "") for c in cols})

    write("ds_por_centro.csv", ds_centro_rows,
          ["periodo", "it", "fecha", "acs", "codigo_centro", "peces_a_sembrar",
           "peso_cosecha_kg", "especie", "archivo"])
    write("ds_por_acs.csv", ds_acs_rows,
          ["periodo", "it", "fecha", "acs", "n_centros", "score", "clasificacion",
           "densidad_txt", "tabla_densidad", "archivo"])
    write("prs_por_empresa.csv", prs_rows,
          ["periodo", "it", "fecha", "titular", "etapa", "pct_prs", "n_peces_max_sembrar",
           "n_acs_limite", "per_acs", "etapas_en_doc", "pct_etapa1", "base_etapa1",
           "pct_etapa2", "base_etapa2", "signo_inferido", "validacion_aritmetica",
           "archivo"])
    print("ds_por_centro:", len(ds_centro_rows))
    print("ds_por_acs:", len(ds_acs_rows))
    print("prs_por_empresa:", len(prs_rows))


if __name__ == "__main__":
    main()
