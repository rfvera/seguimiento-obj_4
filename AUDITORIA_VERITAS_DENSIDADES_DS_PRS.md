# INFORME DE AUDITORIA VERITAS — Cruce de capacidades DS y PRS (IFOP / objetivo_4)

**Fecha:** 2026-12-20 | **Auditor:** VERITAS (agente anti-alucinación) | **Ámbito:** salidas/verificacion/densidades/ + salidas/verificacion/centros_salmon_acs_zona.csv + salidas/verificacion/exposicion_acs_zona.csv

## Metodología aplicada

Cada afirmación se contrastó contra las fuentes recuperadas en esta sesión:
- `ds_por_centro.csv`, `ds_por_acs.csv`, `prs_por_empresa.csv` (extracciones de los IT)
- `centros_salmon_acs_zona.csv` (tabla de centros, 1297 filas / 1292 códigos únicos)
- `auditoria_completa_IT_DAC_771-799_2026-10-27.csv` (auditoría oficial, 29 IT de oct-2026)
- Scripts re-ejecutados de forma independiente con Python (pandas/csv) sin usar los valores reportados como entrada de confianza.

## Tabla de auditoría

| # | Ítem | Valor reportado | Valor verificado | Estado | Observación |
|---|------|-----------------|------------------|--------|-------------|
| 1 | `ds_por_centro.csv` — filas de datos | 507 | 507 | APROBADO | 19 informes nov-2025 + 25 informes may-2026 = 44 informes DS |
| 2 | `ds_por_acs.csv` — filas | 44 | 44 | APROBADO | Coincide con n° de informes DS |
| 3 | `prs_por_empresa.csv` — filas | 77 | 77 | APROBADO | 22 nov-2025 + 26 may-2026 + 29 oct-2026 |
| 4 | Tabla centros — filas / códigos únicos | 1297 / 1292 | 1297 / 1292 | APROBADO | 5 filas duplicadas idénticas; 1292 códigos únicos |
| 5 | DS `peces_autorizados` 2025-11 (suma filas válidas) | 181.696.396 | 181.696.396 | APROBADO | Coincide exactamente con `ds_resumen_por_periodo.csv` |
| 6 | DS `peces_autorizados` 2026-05 (suma filas válidas) | 241.191.566 | 241.191.566 | APROBADO | Coincide exactamente con `ds_resumen_por_periodo.csv` |
| 7 | Conversión biomasa = peces × peso_kg / 1000 | pesos 4,5 / 2,9 kg | Verificado: 271 filas a 4,5 kg, 236 a 2,9 kg | APROBADO | `biomasa_ciclo_t` reproduce la conversión |
| 8 | Biomasa 2025-11 (suma) | 693.889,4 t | 693.889,4 t | APROBADO | Coincide (suma exacta y suma-de-redondeados) |
| 9 | Biomasa 2026-05 (suma) | 892.382,8 t | 892.382,8 t (redondeo x fila) / 892.382,7 t (suma exacta) | CORREGIR | Diferencia 0,1 t por método de redondeo (redondeo x fila vs suma-then-redondeo). Inmaterial, pero documentar método |
| 10 | Cruzaje centros DS: con match en tabla | 504 | 504 | APROBADO | `en_tabla_centros="si"` |
| 11 | Cruzaje centros DS: sin match | 3 (102281, 110938, 110752) | 3: 102281, 110752, 110938 | APROBADO | Idénticos a lo reportado |
| 12 | Duplicado 110928 (IT 271 y 272, may-2026) | 1 duplicado, contado 1 vez | 1: (`2026-05`, `110928`) aparece 2×, excluido en agregados | APROBADO | Coincide |
| 13 | PRS sin porcentaje ni total de peces | 0 | 0 | APROBADO | Todos los 77 informes PRS tienen `pct_prs` y `n_peces_max_sembrar` |
| 14 | PRS validación oct-2026 vs auditoría oficial | 29 / 29 coinciden | 29 / 29 coinciden (PCT y TOTAL) | APROBADO | Re-verificado directamente contra `auditoria_completa_IT_DAC_771-799_2026-10-27.csv`; `coincide="si"` en las 29 filas |
| 15 | PRS `signo_inferido` cargado | 26 | 26 (todas "+") | APROBADO | `validacion_aritmetica="si"` en las 26; 0 mal validadas |
| 16 | PRS porcentajes SIN signo | (reporte implica 26) | 0 | CORREGIR | Ningún `pct_prs` carece de signo: todos llevan "+" o "-". Los 26 son informes donde se cargó `signo_inferido` (signo de etapa 2 cuando difiere de etapa 1); redactar con precisión |
| 17 | PRS `peces_max_sembrar_total` por período | 128.836.596 / 152.207.542 / 195.651.585 | Iguales | APROBADO | 2025-11 / 2026-05 / 2026-10 |
| 18 | Exposición: n° de zonas | 21 | 20 | CORREGIR | `exposicion_acs_zona.csv` tiene 20 zonas (coincide con las 20 zonas macrofauna del CTD). No hay 21ª zona |
| 19 | Exposición: conteos centros vs tabla de centros | 20 zonas con n_centros_salmon | 17/20 coinciden exactamente con `centros_salmon_acs_zona.csv` | CORREGIR (menor) | Diferencias de 1-2 centros: Chiloe central (44 vs 45), Tenaun (28 vs 30), Chacao (16 vs 17). Total exposición 1.052 centros |
| 20 | Exposición: ACS por zona | n_acs reportados | Coinciden con tabla (107 ACS totales) | APROBADO | `n_acs` reproduce `COUNT(DISTINCT acs)` por zona |
| 21 | Guiones largos U+2014 en CSV de densidades + centros | 0 | 0 | APROBADO | Cero ocurrencias en los 13 CSV auditados |
| 22 | Partición zonas × período (`ds_peces_biomasa_por_periodo_zona.csv`) | suma zonas = total período | 181.696.396 / 241.191.566 (OK ambas) | APROBADO | Partición interna consistente |
| 23 | `cifras_informe.csv` (fuente única para .typ) con cifras DS/PRS | — | Ausente (solo tiene CTD) | [ACCIÓN SMITH] | Antes de incorporar al .typ, agregar las cifras DS/PRS a `cifras_informe.csv` o citar los CSV de `densidades/` como fuente |

## Veredicto global

**APROBADO CON CORRECCIONES**

Todas las cifras críticas se verificaron contra fuentes recuperadas en esta sesión y coinciden: 507 registros DS, 44 informes DS, 77 informes PRS, 504/507 centros cruzados, 3 sin match (102281, 110938, 110752), duplicado 110928 contado una vez, 29/29 PRS de oct-2026 válidos contra la auditoría oficial, 0 informes sin porcentaje/peces, 26 signos inferidos (todos "+", 0 mal validados), 0 guiones largos. No queda ningún ítem [NO VERIFICADO] sin declarar.

Las correcciones requeridas son de orden y redacción, no de fondo:
1. **Exposición: 20 zonas, no 21** — corregir el "21" en cualquier texto que vaya al informe.
2. **exposicion_acs_zona.csv**: ajustar Chiloe central (45), Tenaun (30) y Chacao (17) al conteo de la tabla de centros, o documentar el criterio de subconteo si se usa un subconjunto distinto de centros.
3. **Redacción de signos inferidos**: no decir "26 porcentajes sin signo"; decir "26 informes con `signo_inferido` cargado; 0 porcentajes carecen de signo; 0 mal validados".
4. **Biomasa 2026-05**: documentar que el valor reportado (892.382,8 t) usa redondeo por fila; la suma exacta da 892.382,7 t (diferencia 0,1 t, inmaterial).
5. **cifras_informe.csv**: incorporar las cifras DS/PRS antes de compilar el `informe_ambiental.typ`, pues es la única fuente admisible para el documento.

## Acciones para SMITH

- Corregir en el texto del informe (y en cualquier tabla que cite este cruce) el número de zonas de exposición: **20**, no 21.
- Revisar y, si procede, uniformar `exposicion_acs_zona.csv` con `centros_salmon_acs_zona.csv` para Chiloe central, Tenaun y Chacao (diferencias de 1, 2 y 1 centros respectivamente).
- Corregir la redacción del checklist/texto sobre "signos inferidos": 0 pct_prs sin signo; 26 con signo_inferido cargado; 0 mal validados.
- Incorporar las cifras DS/PRS a `salidas/verificacion/cifras_informe.csv` (clave/valor/fuente) antes de recompilar el PDF Typst, o referenciar explícitamente los CSV de `salidas/verificacion/densidades/`.
- Re-ejecutar `cifras_informe.py` tras cualquier cambio y re-comparar `cifras_informe.csv` antes de recompilar el PDF (regla de Pipeline 7).
- Volver a pasar por VERITAS el `.typ` compilado (capa de renderizado/entrega) antes de considerar el bloque APROBADO sin reservas.

Evidencia de verificación: scripts `/tmp/opencode/verificar_densidades.py`, `/tmp/opencode/verificar_dirigido.py`, `/tmp/opencode/verificar_exposicion.py` ejecutados contra los CSV listados; todos los conteos, sumas y cruzajes reproducidos de forma independiente.
