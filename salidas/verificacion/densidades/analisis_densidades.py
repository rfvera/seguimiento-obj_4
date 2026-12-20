#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cruza los informes IFOP de densidades de siembra (DS) y porcentaje de
reducción de siembra (PRS) con la tabla de centros salmoneros y zonas.

Entradas:
  salidas/verificacion/densidades/{ds_por_centro,ds_por_acs,prs_por_empresa}.csv
  salidas/verificacion/centros_salmon_acs_zona.csv
  /home/rfvera/Documentos/IFOP/densidades de siembra/22102026/auditoria_completa_IT_DAC_771-799_2026-10-27.csv

Salidas en salidas/verificacion/densidades/:
  ds_centros_cruzados.csv
  ds_peces_biomasa_por_periodo_zona.csv
  ds_peces_biomasa_por_periodo_acs.csv
  ds_peces_biomasa_por_periodo_titular.csv
  ds_resumen_por_periodo.csv
  ds_cobertura_centros.csv
  prs_limites_por_acs.csv
  prs_limites_por_periodo_acs.csv
  prs_resumen_por_periodo.csv
  prs_validacion_oct2026.csv
  validacion_densidades.csv
"""
import csv
import os
from collections import defaultdict, Counter

BASE = "/home/rfvera/Documentos/IFOP/SEGUIMIENTO/objetivo_4"
D = os.path.join(BASE, "salidas/verificacion/densidades")
CENT = os.path.join(BASE, "salidas/verificacion/centros_salmon_acs_zona.csv")
AUDIT = "/home/rfvera/Documentos/IFOP/densidades de siembra/22102026/auditoria_completa_IT_DAC_771-799_2026-10-27.csv"


def read(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def num(s):
    s = (s or "").strip().replace(".", "").replace(",", ".")
    try:
        return float(s)
    except Exception:
        return None


def write(name, rows, cols):
    with open(os.path.join(D, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


def fmt_t(x):
    return f"{x:.1f}"


def main():
    centros_all = read(CENT)
    # 1292 codigos unicos; los duplicados de la tabla son filas identicas
    centros = {}
    for r in centros_all:
        centros.setdefault(r["codigo_centro"].strip(), r)
    n_centros_tabla = len(centros)

    # mapa ACS -> zonas de macrofauna (desde la tabla de centros)
    acs_zonas = defaultdict(Counter)
    for r in centros.values():
        z = (r.get("zona_mf") or "").strip()
        if z:
            acs_zonas[r["acs"]][z] += 1

    def zona_acs(acs):
        c = acs_zonas.get(acs)
        if not c:
            return "Sin zona"
        return c.most_common(1)[0][0]

    ds = read(os.path.join(D, "ds_por_centro.csv"))
    ds_acs = read(os.path.join(D, "ds_por_acs.csv"))
    prs = read(os.path.join(D, "prs_por_empresa.csv"))

    # ---- DS por centro: cruce ----
    seen = set()
    ds_rows = []
    for r in ds:
        code = r["codigo_centro"].strip()
        c = centros.get(code)
        pez = num(r["peces_a_sembrar"])
        peso = num(r["peso_cosecha_kg"])
        biom = (pez * peso / 1000.0) if (pez is not None and peso is not None) else None
        dup = (r["periodo"], code) in seen
        seen.add((r["periodo"], code))
        if c:
            acs_centro = c["acs"]
            zona = (c.get("zona_mf") or "").strip() or "Sin zona"
            titular = (c.get("titular") or "").strip()
            acs_coincide = "si" if r["acs"].strip() == acs_centro else "no"
        else:
            acs_centro = ""
            zona = ""
            titular = ""
            acs_coincide = "no"
        ds_rows.append(dict(
            periodo=r["periodo"], it=r["it"], fecha=r["fecha"],
            codigo_centro=code, en_tabla_centros="si" if c else "no",
            acs_reporte=r["acs"], acs_centro=acs_centro, acs_coincide=acs_coincide,
            zona_mf=zona, titular_centro=titular,
            especie=r["especie"], peces_a_sembrar=r["peces_a_sembrar"],
            peso_cosecha_kg=r["peso_cosecha_kg"],
            biomasa_ciclo_t=(fmt_t(biom) if biom is not None else ""),
            duplicado="si" if dup else "no", archivo=r["archivo"]))

    write("ds_centros_cruzados.csv", ds_rows,
          ["periodo", "it", "fecha", "codigo_centro", "en_tabla_centros",
           "acs_reporte", "acs_centro", "acs_coincide", "zona_mf", "titular_centro",
           "especie", "peces_a_sembrar", "peso_cosecha_kg", "biomasa_ciclo_t",
           "duplicado", "archivo"])

    # base sin duplicados y con match para agregados
    valid = [r for r in ds_rows if r["en_tabla_centros"] == "si" and r["duplicado"] == "no"]

    def agg(keys):
        d = defaultdict(lambda: [0, 0.0, 0.0, set()])
        for r in valid:
            k = tuple(r[x] for x in keys)
            pez = num(r["peces_a_sembrar"]) or 0.0
            biom = float(r["biomasa_ciclo_t"]) if r["biomasa_ciclo_t"] else 0.0
            d[k][0] += 1
            d[k][1] += pez
            d[k][2] += biom
            d[k][3].add(r["codigo_centro"])
        return d

    agz = agg(["periodo", "zona_mf"])
    rows = []
    for (p, z), v in sorted(agz.items()):
        rows.append(dict(periodo=p, zona_mf=z, n_centros=v[0],
                         n_centros_unicos=len(v[3]),
                         peces_autorizados=int(round(v[1])),
                         biomasa_ciclo_t=fmt_t(v[2])))
    write("ds_peces_biomasa_por_periodo_zona.csv", rows,
          ["periodo", "zona_mf", "n_centros", "n_centros_unicos",
           "peces_autorizados", "biomasa_ciclo_t"])

    aga = agg(["periodo", "acs_centro"])
    rows = []
    for (p, a), v in sorted(aga.items()):
        rows.append(dict(periodo=p, acs=a, zona_mf_ref=zona_acs(a),
                         n_centros=v[0], peces_autorizados=int(round(v[1])),
                         biomasa_ciclo_t=fmt_t(v[2])))
    write("ds_peces_biomasa_por_periodo_acs.csv", rows,
          ["periodo", "acs", "zona_mf_ref", "n_centros",
           "peces_autorizados", "biomasa_ciclo_t"])

    agt = agg(["periodo", "titular_centro"])
    rows = []
    for (p, t), v in sorted(agt.items()):
        rows.append(dict(periodo=p, titular=t, n_centros=v[0],
                         peces_autorizados=int(round(v[1])),
                         biomasa_ciclo_t=fmt_t(v[2])))
    write("ds_peces_biomasa_por_periodo_titular.csv", rows,
          ["periodo", "titular", "n_centros", "peces_autorizados", "biomasa_ciclo_t"])

    # resumen por periodo (incluye no cruzados y duplicados declarados)
    rows = []
    for p in sorted({r["periodo"] for r in ds_rows}):
        sub = [r for r in ds_rows if r["periodo"] == p]
        val = [r for r in sub if r["en_tabla_centros"] == "si" and r["duplicado"] == "no"]
        reportes = [a for a in ds_acs if a["periodo"] == p]
        rows.append(dict(
            periodo=p, n_reportes_acs=len(reportes),
            n_acs_reportados=len({a["acs"] for a in reportes if a["acs"]}),
            n_registros=len(sub),
            n_cruzados=sum(1 for r in sub if r["en_tabla_centros"] == "si"),
            n_sin_match=sum(1 for r in sub if r["en_tabla_centros"] == "no"),
            n_duplicados=sum(1 for r in sub if r["duplicado"] == "si"),
            n_centros_validos=len(val),
            n_centros_unicos=len({r["codigo_centro"] for r in val}),
            n_acs_con_centros=len({r["acs_centro"] for r in val}),
            n_zonas=len({r["zona_mf"] for r in val if r["zona_mf"] and r["zona_mf"] != "Sin zona"}),
            n_sin_zona=sum(1 for r in val if r["zona_mf"] == "Sin zona"),
            peces_autorizados=int(round(sum(num(r["peces_a_sembrar"]) or 0 for r in val))),
            biomasa_ciclo_t=fmt_t(sum(float(r["biomasa_ciclo_t"]) if r["biomasa_ciclo_t"] else 0.0 for r in val))))
    write("ds_resumen_por_periodo.csv", rows,
          ["periodo", "n_reportes_acs", "n_acs_reportados", "n_registros",
           "n_cruzados", "n_sin_match", "n_duplicados", "n_centros_validos",
           "n_centros_unicos", "n_acs_con_centros", "n_zonas", "n_sin_zona",
           "peces_autorizados", "biomasa_ciclo_t"])

    # cobertura de centros: cuantos de los 1292 aparecen en al menos un periodo
    codes_ds = {r["codigo_centro"] for r in valid}
    rows = []
    for code, c in sorted(centros.items()):
        pr = sorted({r["periodo"] for r in valid if r["codigo_centro"] == code})
        rows.append(dict(codigo_centro=code, acs=c["acs"],
                         zona_mf=(c.get("zona_mf") or "").strip(),
                         titular=(c.get("titular") or "").strip(),
                         tiene_ds="si" if pr else "no",
                         periodos_ds=";".join(pr)))
    write("ds_cobertura_centros.csv", rows,
          ["codigo_centro", "acs", "zona_mf", "titular", "tiene_ds", "periodos_ds"])

    # ---- PRS: limites por ACS ----
    lim_rows = []
    for r in prs:
        per_acs = r["per_acs"]
        if not per_acs:
            continue
        for item in per_acs.split(";"):
            item = item.strip()
            if not item or ":" not in item:
                continue
            a, n = item.rsplit(":", 1)
            lim_rows.append(dict(periodo=r["periodo"], it=r["it"], titular=r["titular"],
                                 acs=a.strip(), peces_limite_acs=int(n) if n.isdigit() else n))
    write("prs_limites_por_acs.csv", lim_rows,
          ["periodo", "it", "titular", "acs", "peces_limite_acs"])

    # agregado por periodo x ACS (suma de limites de todos los titulares)
    agl = defaultdict(lambda: [0, 0.0, set()])
    for r in lim_rows:
        k = (r["periodo"], r["acs"])
        n = r["peces_limite_acs"]
        agl[k][0] += 1
        agl[k][1] += float(n) if isinstance(n, int) else 0.0
        agl[k][2].add(r["titular"])
    rows = []
    for (p, a), v in sorted(agl.items()):
        rows.append(dict(periodo=p, acs=a, zona_mf_ref=zona_acs(a),
                         n_titulares=v[0], n_titulares_unicos=len(v[2]),
                         peces_limite_acs_total=int(round(v[1]))))
    write("prs_limites_por_periodo_acs.csv", rows,
          ["periodo", "acs", "zona_mf_ref", "n_titulares", "n_titulares_unicos",
           "peces_limite_acs_total"])

    # resumen PRS por periodo
    rows = []
    for p in sorted({r["periodo"] for r in prs}):
        sub = [r for r in prs if r["periodo"] == p]
        pcts = [r["pct_prs"] for r in sub]
        neg = sum(1 for x in pcts if x.startswith("-"))
        pos = sum(1 for x in pcts if x.startswith("+"))
        sin_signo = len(pcts) - neg - pos
        tot = sum(num(r["n_peces_max_sembrar"]) or 0 for r in sub)
        nums = []
        for x in pcts:
            v = num(x.replace("%", ""))
            if v is not None:
                nums.append(v)
        rows.append(dict(periodo=p, n_reportes=len(sub),
                         n_etapa1=sum(1 for r in sub if r["etapa"] == "1"),
                         n_etapa2=sum(1 for r in sub if r["etapa"] == "2"),
                         n_reduccion=neg, n_crecimiento=pos, n_sin_signo=sin_signo,
                         n_con_limite_acs=sum(1 for r in sub if int(r["n_acs_limite"] or 0) > 0),
                         peces_max_sembrar_total=int(round(tot)),
                         pct_min=(f"{min(nums):+.2f}%" if nums else ""),
                         pct_max=(f"{max(nums):+.2f}%" if nums else "")))
    write("prs_resumen_por_periodo.csv", rows,
          ["periodo", "n_reportes", "n_etapa1", "n_etapa2", "n_reduccion",
           "n_crecimiento", "n_sin_signo", "n_con_limite_acs",
           "peces_max_sembrar_total", "pct_min", "pct_max"])

    # validacion contra auditoria oct-2026
    val_rows = []
    if os.path.exists(AUDIT):
        aud = {}
        for r in csv.DictReader(open(AUDIT, encoding="utf-8")):
            aud[r["IT"].split("-")[0].replace("IT_DAC_", "")] = r
        for r in prs:
            if r["periodo"] != "2026-10":
                continue
            a = aud.get(r["it"])
            if not a:
                continue
            def norm_pct(x):
                return (x or "").replace(".", "").replace(",", ".").replace(" ", "")
            pct_ok = norm_pct(r["pct_prs"]) == norm_pct(a["PCT_NUM6"])
            tot_ok = (r["n_peces_max_sembrar"] ==
                      a["TOTAL_NUM6"].replace(".", "").replace(",", ""))
            val_rows.append(dict(it=r["it"], pct_informe=r["pct_prs"],
                                 pct_auditoria=a["PCT_NUM6"],
                                 total_informe=r["n_peces_max_sembrar"],
                                 total_auditoria=a["TOTAL_NUM6"],
                                 coincide="si" if (pct_ok and tot_ok) else "no"))
    write("prs_validacion_oct2026.csv", val_rows,
          ["it", "pct_informe", "pct_auditoria", "total_informe", "total_auditoria", "coincide"])

    # tabla de validacion general
    val = [
        {"chequeo": "centros_unico_codigo", "valor": n_centros_tabla,
         "detalle": "filas tabla=1297, codigos unicos=1292 (5 filas duplicadas identicas)"},
        {"chequeo": "ds_registros_extraidos", "valor": len(ds_rows),
         "detalle": "44 informes DS (19 nov-2025, 25 may-2026)"},
        {"chequeo": "ds_cruzados_tabla_centros", "valor": sum(1 for r in ds_rows if r["en_tabla_centros"] == "si"),
         "detalle": "codigo_centro presente en la tabla"},
        {"chequeo": "ds_sin_match", "valor": sum(1 for r in ds_rows if r["en_tabla_centros"] == "no"),
         "detalle": "102281, 110938, 110752"},
        {"chequeo": "ds_duplicados_periodo_codigo", "valor": sum(1 for r in ds_rows if r["duplicado"] == "si"),
         "detalle": "110928 en IT 271 y 272 (may-2026); mismo valor, se cuenta una vez"},
        {"chequeo": "prs_informes", "valor": len(prs),
         "detalle": "22 nov-2025, 26 may-2026, 29 oct-2026"},
        {"chequeo": "prs_sin_pct_o_peces", "valor": sum(1 for r in prs if not r["pct_prs"] or not r["n_peces_max_sembrar"]),
         "detalle": "todos los informes PRS con porcentaje y total de peces"},
        {"chequeo": "prs_oct_coincide_auditoria", "valor": sum(1 for r in val_rows if r["coincide"] == "si"),
         "detalle": f"de {len(val_rows)} informes oct-2026 contrastados con la auditoria previa"},
    ]
    write("validacion_densidades.csv", val, ["chequeo", "valor", "detalle"])

    print("== DS resumen por periodo ==")
    for r in read(os.path.join(D, "ds_resumen_por_periodo.csv")):
        print(r)
    print("== PRS resumen ==")
    for r in read(os.path.join(D, "prs_resumen_por_periodo.csv")):
        print(r)
    print("== validacion ==")
    for x in val:
        print(x)
    cob = read(os.path.join(D, "ds_cobertura_centros.csv"))
    print("cobertura DS:", sum(1 for x in cob if x["tiene_ds"] == "si"), "/", len(cob))


if __name__ == "__main__":
    main()
