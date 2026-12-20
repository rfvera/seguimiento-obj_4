# Plan de trabajo — Capacidad productiva autorizada (DS + PRS)

## Contexto
Cruce de informes IFOP de densidades de siembra (DS) y porcentaje de reducción de siembra (PRS) con la tabla de centros salmoneros y zonas de macrofauna, para integrar la capacidad productiva autorizada al análisis de exposición de objetivo_4.

## Fuentes de datos (verificadas)
- `salidas/verificacion/densidades/ds_por_centro.csv` — 507 filas, peces autorizados, peso cosecha, especie por centro (2 períodos: 2025-11, 2026-05).
- `salidas/verificacion/densidades/ds_por_acs.csv` — 44 filas, clasificación bioseguridad, densidad por ACS.
- `salidas/verificacion/densidades/prs_por_empresa.csv` — 77 filas, % reducción siembra, peces máx, límite por ACS (3 períodos: 2025-11, 2026-05, 2026-10).
- `salidas/verificacion/centros_salmon_acs_zona.csv` — 1.297 filas, 1.292 códigos únicos, con acs, zona_mf, titular.
- `salidas/verificacion/exposicion_acs_zona.csv` — 21 zonas con n_centros_salmon, n_acs, n_tend_fondo_sig, n_tend_anom_sig.

## Tareas y asignación

| Tarea | Agente | Entregable | Fuente requerida | Estado |
|-------|--------|------------|------------------|--------|
| Extracción DS/PRS reproducible | SMITH (ya hecho) | `extraer_informes_ifop.py`, CSVs de salida | 121 PDF IT_DAC | Completado |
| Cruce DS + tabla de centros | SMITH (ya hecho) | `ds_centros_cruzados.csv`, agregados por zona/ACS/titular | `centros_salmon_acs_zona.csv` | Completado |
| Análisis estadístico del cruce | DATA | Informe con correlaciones, ratios, top zonas/titulares | CSV de densidades + exposición | En curso |
| Interpretación ecológica | GALATEA | Zonas prioritarias, relación capacidad vs tendencias CTD | CSV de densidades + exposición + CTD | En curso |
| Auditoría de cifras y citas | VERITAS | Tabla de auditoría, veredicto APROBADO/RECHAZADO | Todos los CSV de salida | En curso |
| Redacción sección informe | JC | Nueva sección Typst + actualización resumen y conclusiones | Resultados DATA, GALATEA, VERITAS | Pendiente |
| Corrección del informe Typst + recompilar | SMITH | `informe_ambiental.pdf` actualizado | `informe_ambiental.typ` + sección JC | Pendiente |
| Auditoría final y entrega | SMITH + VERITAS | Registro de verificación, declaración de limitaciones | PDF compilado | Pendiente |

## Cifras clave ya verificadas (pre-auditoría VERITAS)

**DS — Densidades de siembra (peces autorizados a sembrar):**
- 2025-11: 181.696.396 peces, biomasa 693.889,4 t/ciclo, 224 centros, 10 zonas
- 2026-05: 241.191.566 peces, biomasa 892.382,8 t/ciclo, 279 centros, 13 zonas

**PRS — Porcentaje reducción de siembra:**
- 2025-11: 22 informes, peces máx total 128.836.596, pct -13% a +3%
- 2026-05: 26 informes, peces máx total 152.207.542, pct -12% a +3%
- 2026-10: 29 informes, peces máx total 195.651.585, pct -18% a +3%

**Validación PRS oct-2026:** 29/29 coincide con auditoría oficial.

**Brecha exposición vs DS:**
- Zonas con centros expuestos pero sin informe DS: Reloncaví (46), Calbuco (23), Estuario (22), Chacao (16), Desertores (9), Ancud (1), Chaitén (17).
- Aysén: 187 centros expuestos, solo 25 con DS (ratio 7,48).
- Moraleda: 196 centros expuestos, solo 61 con DS (ratio 3,21).

## Reglas de estilo
- Sin guiones largos (U+2014). Usar dos puntos, coma o punto y coma.
- Todas las cifras con cita de fuente (CSV de salida + script).
- Distinguir evidencia de dato / inferencia razonada / hipótesis.
- No inventar datos, DOI ni resultados.
- Recompilar PDF con `typst compile informe/informe_ambiental.typ`.
- Figuras a 300 dpi si se agregan.
