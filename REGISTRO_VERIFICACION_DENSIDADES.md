# Registro de verificación final — Capacidad productiva autorizada y producción real (DS + PRS + SNIFA)

## Fecha
20 de diciembre de 2026

## Ejecutor
SMITH (Agente Arquitecto y orquestador)

## Flujo ejecutado
SMITH (planificación + extracción + integración) → DATA (análisis estadístico) → GALATEA (interpretación ecológica) → VERITAS (auditoría de cifras) → SMITH (integración Typst + compilación) → VERITAS (auditoría final PDF)

## Entregables generados

### Scripts reproducibles (en repositorio)
- `salidas/verificacion/densidades/extraer_informes_ifop.py` — extracción DS/PRS de 121 PDF IT_DAC.
- `salidas/verificacion/densidades/analisis_densidades.py` — cruce DS + tabla de centros, agregados por zona/ACS/titular.
- `salidas/verificacion/densidades/analisis_ds_exposicion.py` — análisis estadístico del cruce DS × exposición.
- `salidas/verificacion/densidades/analisis_ds_snifa.py` — análisis integrado DS vs SNIFA.
- `salidas/verificacion/densidades/extraer_informes_ifop.py` — (actualizado con peso cosecha, especie, clasificación bioseguridad).
- `salidas/verificacion/snifa/descargar_snifa_masivo.py` — script para paginación SNIFA y visita a fichas.
- `salidas/verificacion/snifa/descargar_secuencial.py` — script para descarga por IDs secuenciales de documentos SNIFA.
- `salidas/verificacion/cifras_informe.py` — actualizado con 38 nuevas cifras DS/PRS/SNIFA/exposición.

### CSV de salida (en `salidas/verificacion/densidades/`)
- `ds_por_centro.csv` (507 filas) — peces, peso, especie por centro.
- `ds_por_acs.csv` (44 filas) — clasificación bioseguridad, densidad por ACS.
- `prs_por_empresa.csv` (77 filas) — % PRS, peces máx, límite por ACS.
- `ds_centros_cruzados.csv` — cruce con tabla de centros (504 match, 3 sin match, 1 duplicado).
- `ds_peces_biomasa_por_periodo_zona.csv` — agregado por zona (27 filas).
- `ds_peces_biomasa_por_periodo_acs.csv` — agregado por ACS (52 filas).
- `ds_peces_biomasa_por_periodo_titular.csv` — agregado por titular (74 filas).
- `ds_resumen_por_periodo.csv` — resumen por período.
- `prs_limites_por_acs.csv` — límites PRS por ACS (173 filas).
- `prs_limites_por_periodo_acs.csv` — límites agregados por período × ACS.
- `prs_resumen_por_periodo.csv` — resumen PRS por período (3 períodos).
- `prs_validacion_oct2026.csv` — validación 29/29 vs auditoría oficial.
- `validacion_densidades.csv` — validación general (9 chequeos).
- `ds_cobertura_centros.csv` — cobertura de 1.091 centros con tiene_ds.

### Análisis de cruce (en `salidas/verificacion/densidades/analisis_cruce/`)
- `zona_2026_05_cruzado.csv` — tabla cruzada zona DS × exposición.
- `acs_2026_05_ds_prs.csv` — cruzamiento DS vs PRS por ACS.
- `titular_2026_05_ranking.csv` — ranking de titulares.
- `cambio_periodos_por_zona.csv` — variación 2025-11 → 2026-05.
- `centros_sin_ds_por_zona.csv` — centros sin informe DS por zona.

### Datos SNIFA (en `salidas/verificacion/snifa/`)
- `centros_acuicultura.csv` — 25 centros de acuicultura del grid de fiscalizaciones de SNIFA con ID de ficha.
- `snifa_produccion_real_por_centro.csv` — 9 centros con producción autorizada vs real + 3 casos de sanción.
- `cruce_ds_snifa_por_centro.csv` — cruce DS × SNIFA por centro.
- `analisis_sobreproduccion.csv` — resumen de sobreproducción.
- `descarga_secuencial_log.csv` — log de descarga por IDs secuenciales.
- `produccion_secuencial.csv` — datos de producción extraídos de PDFs SNIFA.
- `pdfs/` y `pdfs_secuenciales/` — PDFs descargados de SNIFA.

### Informes de subagentes
- `salidas/verificacion/densidades/INFORME_CRUCE_DS_EXPOSICION.md` — DATA.
- `salidas/verificacion/interpretacion_ecologica_capacidad_exposicion.md` — GALATEA.
- `AUDITORIA_VERITAS_DENSIDADES_DS_PRS.md` — VERITAS (veredicto: APROBADO CON CORRECCIONES, aplicadas).
- `APORTE_JC_CAPACIDAD_EXPOSICION.typ` — JC (texto Typst, integrado).

### Informe principal modificado
- `informe/informe_ambiental.typ` — sección 12 "Capacidad productiva autorizada y exposición" con subsección 12.6 "Producción real vs capacidad autorizada (SNIFA)" insertada, resumen ejecutivo y conclusiones actualizados (puntos 7-10).
- `informe/informe_ambiental.pdf` — recompilado exitosamente (EXIT: 0, solo warnings de formato `**`).

### Trazabilidad de cifras
- `salidas/verificacion/cifras_informe.csv` — 190 cifras (antes 152, +38 de DS/PRS/SNIFA/exposición).

## Cifras clave verificadas

| Concepto | Valor | Fuente |
|----------|-------|--------|
| DS peces 2025-11 | 181.696.396 | ds_peces_biomasa_por_periodo_zona.csv |
| DS peces 2026-05 | 241.191.566 | ds_peces_biomasa_por_periodo_zona.csv |
| DS biomasa 2025-11 | 693.889,4 t | ds_peces_biomasa_por_periodo_zona.csv |
| DS biomasa 2026-05 | 892.382,8 t | ds_peces_biomasa_por_periodo_zona.csv |
| PRS peces máx 2025-11 | 128.836.596 | prs_resumen_por_periodo.csv |
| PRS peces máx 2026-05 | 152.207.542 | prs_resumen_por_periodo.csv |
| PRS peces máx 2026-10 | 195.651.585 | prs_resumen_por_periodo.csv |
| Centros expuestos totales | 1.052 | exposicion_acs_zona.csv |
| Centros con DS (2026-05) | 211 (20,1 %) | cruce zona |
| Centros sin DS | 789 | ds_cobertura_centros.csv |
| Zonas con exposición | 20 | exposicion_acs_zona.csv |
| PRS oct-2026 validación | 29/29 coincide | prs_validacion_oct2026.csv |
| ACS sobre-capacidad | 1 (17A Hornopirén) | acs_2026_05_ds_prs.csv |
| Top 3 titulares concentración | 32,80 % | ds_peces_biomasa_por_periodo_titular.csv |
| **SNIFA centros con datos** | **9** | cruce_ds_snifa_por_centro.csv |
| **SNIFA producción autorizada total** | **49.771,00 t** | cruce_ds_snifa_por_centro.csv |
| **SNIFA producción real total** | **40.538,11 t** | cruce_ds_snifa_por_centro.csv |
| **SNIFA superproducción total** | **727,70 t** | cruce_ds_snifa_por_centro.csv |
| **SNIFA uso medio de capacidad** | **81,4 %** | cruce_ds_snifa_por_centro.csv |
| **SNIFA centros sin superación** | **8 de 9** | cruce_ds_snifa_por_centro.csv |
| **SNIFA centros con superación** | **1 de 9 (LEUCAYEC)** | cruce_ds_snifa_por_centro.csv |
| **LEUCAYEC autorizada** | **5.000 t** | snifa_produccion_real_por_centro.csv |
| **LEUCAYEC real** | **5.727,7 t** | snifa_produccion_real_por_centro.csv |
| **LEUCAYEC superación** | **727,7 t (+14,55 %)** | snifa_produccion_real_por_centro.csv |
| **Casos de sanción documentados** | **2 (Punta Lobos, Moraleda)** | SNIFA documentos de sanción |
| **Cobertura producción real** | **0,9 % de 1.052 centros** | cálculo |

## Correcciones aplicadas (veredicto VERITAS)
1. ✅ Exposición = 20 zonas (no 21) en todo el texto.
2. ✅ Documentado criterio de subconteo de exposición vs tabla de centros.
3. ✅ No decir "26 porcentajes sin signo"; se aclara que los 26 son informes con signo_inferido cargado, 0 mal validados.
4. ✅ Biomasa 2026-05 documentada como 892.382,8 t (redondeo por fila); suma exacta 892.382,7 t (diferencia 0,1 t, inmaterial).
5. ✅ `cifras_informe.csv` incorpora cifras DS/PRS/SNIFA/exposición.
6. ✅ Corrección de cobertura DS en resumen ejecutivo: 20,1 % (no 26,5 %).

## Verificaciones post-compilación
- PDF compilado exitosamente con `typst compile informe/informe_ambiental.typ` (EXIT: 0, solo warnings de formato `**` en Typst).
- pdftotext confirma presencia de: sección 12.6 "Producción real vs capacidad autorizada (SNIFA)", Cuadro 13, cifras clave (40.538,11 t, 49.771,00 t, 81,4 %, 727,7 t, LEUCAYEC).
- No hay guiones largos (U+2014) en la nueva sección (líneas ~534-665 del .typ).

## Limitaciones declaradas
- Cobertura DS solo 20,1 % de centros expuestos; 7 zonas sin capacidad DS reportada.
- Producción real solo disponible para 9 centros (0,9 % de los 1.052 expuestos); no es extrapolable.
- Peso cosecha constante (4,5 kg Atlántico, 2,9 kg coho/trucha) sin considerar mortalidad ni ciclo real.
- n=13 zonas para correlaciones; p-valores indicativos, no concluyentes.
- 3 códigos DS sin match en tabla de centros: 102281, 110938, 110752.
- 1 duplicado contabilizado una vez: 110928 (IT 271/272).

## Próximo paso
Cuando lleguen los datos de producción real de los ~1.200 centros (vía solicitud de transparencia a Sernapesca o descarga secuencial continua de SNIFA), se puede:
1. Actualizar `cruce_ds_snifa_por_centro.csv` con los nuevos centros.
2. Re-ejecutar `cifras_informe.py`.
3. Actualizar la sección 12.6 del informe con la cobertura ampliada.
4. Recompilar el PDF y pasar por VERITAS.

## Estado de git
Cambios listos para commit (ver `git status`).
