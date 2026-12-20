# Informe de análisis: cruce capacidad productiva autorizada (DS) vs exposición de centros salmoneros por zona de macrofauna

**Proyecto:** IFOP Seguimiento / objetivo_4  
**Agente:** DATA (Agente de Análisis y Procesamiento de Datos)  
**Entorno:** Python 3.11, pandas 3.0.2, scipy (entorno `~/miniconda3/envs/r_env`)  
**Fecha de ejecución:** 2026-12-20  
**Script reproducible:** `salidas/verificacion/densidades/analisis_ds_exposicion.py`  
**Datos fuente:** archivos CSV bajo `salidas/verificacion/` (no se modificaron los `.xlsx` de origen).

---

## 1. Datos y variables

| Fuente | Filas | Columnas clave | Períodos |
|---|---|---|---|
| `exposicion_acs_zona.csv` | 20 (una por zona) | `zona_mf`, `n_centros_salmon`, `n_acs`, `n_tend_fondo_sig`, `n_tend_anom_sig` | — |
| `ds_peces_biomasa_por_periodo_zona.csv` | 27 | `periodo`, `zona_mf`, `n_centros`, `peces_autorizados`, `biomasa_ciclo_t` | 2025-11, 2026-05 |
| `ds_peces_biomasa_por_periodo_acs.csv` | 52 | `periodo`, `acs`, `zona_mf_ref`, `n_centros`, `peces_autorizados`, `biomasa_ciclo_t` | 2025-11, 2026-05 |
| `ds_peces_biomasa_por_periodo_titular.csv` | 74 | `periodo`, `titular`, `n_centros`, `peces_autorizados`, `biomasa_ciclo_t` | 2025-11, 2026-05 |
| `prs_limites_por_periodo_acs.csv` | 63 | `periodo`, `acs`, `zona_mf_ref`, `n_titulares`, `peces_limite_acs_total` | 2025-11, 2026-05, 2026-10 |
| `prs_resumen_por_periodo.csv` | 3 | `periodo`, `peces_max_sembrar_total`, `pct_min`, `pct_max` | 2025-11, 2026-05, 2026-10 |
| `ds_cobertura_centros.csv` | 1.091 | `codigo_centro`, `acs`, `zona_mf`, `titular`, `tiene_ds`, `periodos_ds` | — |
| `validacion_densidades.csv` | 9 | `chequeo`, `valor`, `detalle` | — |
| `centros_salmon_acs_zona.csv` | 1.297 | `codigo_centro`, `acs`, `zona_mf`, `titular` | — |
| `ds_centros_cruzados.csv` | 507 | `periodo`, `it`, `codigo_centro`, `en_tabla_centros`, `especie`, `peces_a_sembrar`, `peso_cosecha_kg`, `biomasa_ciclo_t`, `duplicado` | 2025-11, 2026-05 |

**Tasas de conversión (verificadas, desde DS):**  
- Peso cosecha: 4,5 kg para salmón del Atlántico; 2,9 kg para salmón coho / trucha.  
- Biomasa por ciclo (t) = peces × peso_kg / 1000.

**Unidades:** peces (cantidad), biomasa_ciclo_t (toneladas por ciclo de siembra).

---

## 2. Calidad de datos y vacíos (Ejecución E)

Todos los chequeos provienen de `validacion_densidades.csv`, generado independientemente del pipeline de densidades.

| Chequeo | Valor | Detalle |
|---|---|---|
| Centros únicos por código | 1.292 | 1.297 filas, 5 filas duplicadas idénticas |
| DS registros extraídos | 507 | 44 informes DS (19 en nov-2025, 25 en may-2026) |
| DS cruzados con tabla de centros | 504 | `codigo_centro` presente en la tabla de centros |
| DS sin match | 3 | **102281, 110938, 110752** |
| DS duplicados (período × código) | 1 | **110928** en IT 271 y IT 272 (may-2026); mismo valor, se cuenta una vez |
| PRS informes | 77 | 22 nov-2025, 26 may-2026, 29 oct-2026 |
| PRS sin porcentaje ni peces | 0 | todos los informes PRS con porcentaje y total de peces |
| PRS oct-2026 coincide con auditoría | 29 | de 29 informes contrastados con la auditoría previa |

### E.1 Centros expuestos sin informe DS

De los centros en `ds_cobertura_centros.csv` con `tiene_ds == "no"`:

- **Total centros expuestos sin informe DS: 789** (de 1.091 filas en la cobertura).
- Zonas que acumulan más centros sin DS:

| zona_mf | n_centros_sin_ds |
|---|---:|
| Aysén | 110 |
| Guaitecas | 108 |
| Moraleda | 105 |
| Butachauques | 46 |
| Reloncaví | 46 |
| Quellón | 35 |
| Pta. Arenas | 32 |
| Tenaun | 25 |
| Hornopirén | 23 |
| Natales | 23 |
| Estuario | 22 |
| Chaitén | 17 |
| Chiloé central | 12 |
| Chacao | 10 |
| Puyuhuapi | 10 |
| Ayacara | 9 |
| Desertores | 9 |
| Calbuco | 8 |
| Chaulinec | 7 |
| Ancud | 1 |

Archivo de salida: `salidas/verificacion/densidades/analisis_cruce/centros_sin_ds_por_zona.csv`.

### E.2 Códigos DS sin match en tabla de centros

**102281, 110938, 110752** (3 códigos). Aparecen en `ds_centros_cruzados.csv` con `en_tabla_centros == "no"`. No tienen zona_mf ni titular asignable desde la tabla de centros.  
*Estado: dato verificado en el cruce; la ausencia de zona es un vacío de información, no un error de cálculo.*

### E.3 Duplicado 110928

El código 110928 aparece en IT 271 (ACS 28C) e IT 272 (ACS 29), may-2026, con el mismo valor (1.200.000 peces coho, 3.480 t). Se cuenta una vez en los agregados.

---

## 3. Análisis por zona — período 2026-05 (Tarea A)

El cruce combina `ds_peces_biomasa_por_periodo_zona.csv` (capacidad autorizada) con `exposicion_acs_zona.csv` (exposición ambiental). Se unen por `zona_mf`. Solo 13 de las 20 zonas exposicionadas tienen informe DS en 2026-05. Las 7 zonas restantes (Estuario, Calbuco, Chacao, Ancud, Chaitén, Desertores, Reloncaví) tienen centros expuestos pero **sin capacidad DS reportada**.

### 3.1 Tabla cruzada por zona (orden norte-sur)

| zona_mf | n_centros (DS) | n_centros_salmon (exp.) | n_acs | peces_autorizados | biomasa_ciclo_t | n_tend_anom_sig | biomasa por centro expuesto (t) | peces por centro expuesto | centros expuestos / centros con DS | % centros sin DS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pta. Arenas | 1 | 53 | 11 | 945.000 | 4.252,5 | 0 | 80,24 | 17.830,19 | 53,00 | 98,11 % |
| Natales | 12 | 38 | 10 | 14.110.200 | 63.496,0 | 0 | 1.670,95 | 371.321,05 | 3,17 | 68,42 % |
| Aysén | 25 | 187 | 19 | 19.386.000 | 71.285,0 | 40 | 381,20 | 103.668,45 | 7,48 | 86,63 % |
| Puyuhuapi | 30 | 40 | 4 | 24.948.400 | 96.738,2 | 44 | 2.418,46 | 623.710,00 | 1,33 | 25,00 % |
| Moraleda | 61 | 196 | 17 | 44.346.805 | 149.582,1 | 6 | 763,17 | 226.259,21 | 3,21 | 68,88 % |
| Guaitecas | 19 | 146 | 8 | 15.272.530 | 65.846,4 | 0 | 451,00 | 104.606,37 | 7,68 | 86,99 % |
| Quellón | 2 | 56 | 4 | 3.550.656 | 14.536,9 | 21 | 259,59 | 63.404,57 | 28,00 | 96,43 % |
| Chiloé central | 32 | 44 | 3 | 38.284.662 | 141.793,1 | 0 | 3.222,57 | 870.105,95 | 1,38 | 27,27 % |
| Chaulinec | 3 | 20 | 3 | 3.845.000 | 15.790,5 | 0 | 789,53 | 192.250,00 | 6,67 | 85,00 % |
| Ayacara | 3 | 21 | 4 | 2.702.150 | 9.010,3 | 0 | 429,06 | 128.673,81 | 7,00 | 85,71 % |
| Tenaun | 3 | 28 | 2 | 3.500.000 | 10.150,0 | 0 | 362,50 | 125.000,00 | 9,33 | 89,29 % |
| Butachauques | 7 | 53 | 4 | 7.218.807 | 28.004,6 | 52 | 528,39 | 136.203,91 | 7,57 | 86,79 % |
| Hornopirén | 13 | 36 | 3 | 14.383.174 | 53.971,8 | 0 | 1.499,22 | 399.532,61 | 2,77 | 63,89 % |

**Zonas con exposición pero sin DS en 2026-05 (sin fila en el cruce):** Chaitén, Desertores, Ancud, Chacao, Calbuco, Reloncaví, Estuario.

### 3.2 Métricas globales (zonas con DS, 2026-05)

| Métrica | Valor |
|---|---:|
| Zonas con DS reportadas | 13 |
| Peces autorizados totales (DS) | 241.191.566 |
| Biomasa total autorizada por ciclo (DS) | 892.382,80 t |
| Centros con informe DS | 211 (en las 13 zonas con cruce) |
| Centros expuestos totales (13 zonas) | 918 |
| Centros expuestos sin DS (en las 13 zonas) | 707 |
| **Ratio centros expuestos / centros con DS** | **4,35** (es decir, por cada centro con informe DS hay 4,35 centros expuestos sin él) |
| % centros expuestos sin DS (13 zonas) | 77,02 % |

### 3.3 Correlaciones de Pearson (n = 13 zonas)

| Par de variables | r | p | n | Significativo (α=0,05) |
|---|---:|---:|---:|---|
| biomasa_ciclo_t vs n_centros_salmon | 0,5116 | 0,0739 | 13 | No |
| biomasa_ciclo_t vs n_tend_anom_sig | 0,0584 | 0,8496 | 13 | No |
| peces_autorizados vs n_tend_anom_sig | 0,0533 | 0,8626 | 13 | No |

Interpretación: con n=13 no se detecta evidencia estadística de relación lineal entre la capacidad autorizada por zona y la cantidad de centros expuestos ni con el número de tendencias de anomalía significativas. La correlación más fuerte (r=0,51) no alcanza significación (p=0,0739). Con este n pequeño, el test tiene baja potencia.

Archivo de salida: `salidas/verificacion/densidades/analisis_cruce/zona_2026_05_cruzado.csv`.

### 3.4 Top 5 zonas por biomasa autorizada por ciclo (2026-05)

| Puesto | zona_mf | biomasa_ciclo_t (t) | peces_autorizados | n_centros (DS) | n_centros_salmon (exp.) |
|---|---|---:|---:|---:|---:|
| 1 | Sin zona | 167.925,4 | 48.698.182 | 68 | — |
| 2 | Moraleda | 149.582,1 | 44.346.805 | 61 | 196 |
| 3 | Chiloé central | 141.793,1 | 38.284.662 | 32 | 44 |
| 4 | Puyuhuapi | 96.738,2 | 24.948.400 | 30 | 40 |
| 5 | Aysén | 71.285,0 | 19.386.000 | 25 | 187 |

Nota: "Sin zona" agrupa centros sin zona_mf asignada en el reporte de DS; no entra en el cruce de exposición porque no hay fila correspondiente.

### 3.5 Alta capacidad / baja exposición y viceversa

Usando la mediana de biomasa (58.733,90 t) y la mediana de centros expuestos (37) como puntos de corte sobre las 13 zonas con cruce:

- **Alta capacidad autorizada / baja exposición:** ninguna zona cumple ambas condiciones simultáneamente.
- **Baja capacidad / alta exposición:** Pta. Arenas (4.252,5 t, 53 centros), Quellón (14.536,9 t, 56 centros), Butachauques (28.004,6 t, 53 centros). Estas zonas concentran muchos centros expuestos con poca capacidad DS reportada — coherente con que la mayoría de sus centros no tiene informe DS (ratio expuestos/DS de 53,00 en Pta. Arenas, 28,00 en Quellón).

---

## 4. Análisis por ACS — período 2026-05 (Tarea B)

Cruce de `ds_peces_biomasa_por_periodo_acs.csv` con `prs_limites_por_periodo_acs.csv` por `acs`. 22 ACS tienen DS en 2026-05; 26 ACS tienen límite PRS. Hay 3 ACS solo en PRS sin DS (29, 51A, 51B, 51C) y ACS con DS sin PRS (ninguno en este filtro inner; el outer muestra 51 con DS pero sin PRS, y 51A/51B/51C solo PRS).

### 4.1 Cruzamiento DS vs PRS por ACS (2026-05)

| acs | zona (DS) | zona (PRS) | n_centros (DS) | peces_autorizados (DS) | biomasa_ciclo_t (DS) | n_titulares (PRS) | peces_límite (PRS) | ratio DS/PRS | diferencia (DS − PRS) | sobre-capacidad |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 10A | Chiloé central | Chiloé central | 27 | 31.614.000 | 109.907,9 | 11 | 42.840.000 | 0,7380 | −11.226.000 | No |
| 10B | Chiloé central | Chiloé central | 12 | 14.650.662 | 56.435,2 | 7 | 22.033.000 | 0,6649 | −7.382.338 | No |
| 12B | Quellón | Quellón | 6 | 7.150.656 | 25.136,9 | 2 | 7.550.000 | 0,9471 | −399.344 | No |
| 17A | Hornopirén | Hornopirén | 23 | 22.687.103 | 83.293,0 | 6 | 21.326.550 | 1,0638 | +1.360.553 | **Sí** |
| 18B | Guaitecas | Guaitecas | 10 | 7.648.106 | 32.976,5 | 5 | 8.548.106 | 0,8947 | −900.000 | No |
| 19A | Guaitecas | Guaitecas | 13 | 10.427.596 | 45.484,2 | 4 | 13.042.560 | 0,7995 | −2.614.964 | No |
| 21B | Moraleda | Moraleda | 43 | 25.842.251 | 85.646,3 | 6 | 49.438.970 | 0,5227 | −23.596.719 | No |
| 22B | Moraleda | Moraleda | 5 | 5.455.555 | 21.741,1 | 2 | 7.211.110 | 0,7565 | −1.755.555 | No |
| 22C | Aysén | Aysén | 3 | 3.140.000 | 14.130,0 | 1 | 3.500.000 | 0,8971 | −360.000 | No |
| 23C | Aysén | Aysén | 10 | 5.658.000 | 25.461,0 | 4 | 7.857.000 | 0,7201 | −2.199.000 | No |
| 28B-1 | Aysén | Aysén | 16 | 10.647.000 | 33.879,5 | 5 | 12.417.000 | 0,8575 | −1.770.000 | No |
| 28C | Aysén | Aysén | 1 | 1.200.000 | 3.480,0 | 1 | 2.400.000 | 0,5000 | −1.200.000 | No |
| 29 | — | Aysén | — | — | — | 2 | 2.700.000 | — | — | — |
| 31B | Moraleda | Moraleda | 10 | 7.966.400 | 26.302,5 | 5 | 11.549.000 | 0,6898 | −3.582.600 | No |
| 32 | Puyuhuapi | Puyuhuapi | 39 | 32.188.400 | 119.711,8 | 7 | 43.540.000 | 0,7393 | −11.351.600 | No |
| 33 | Moraleda | Moraleda | 32 | 24.378.053 | 77.368,8 | 8 | 39.427.240 | 0,6183 | −15.049.187 | No |
| 43A | Natales | Natales | 3 | 3.780.000 | 17.010,0 | 1 | 3.780.000 | 1,0000 | 0 | No |
| 44 | Natales | Natales | 1 | 880.000 | 3.960,0 | 1 | 880.000 | 1,0000 | 0 | No |
| 45 | Natales | Natales | 5 | 5.837.337 | 26.268,0 | 2 | 6.944.440 | 0,8406 | −1.107.103 | No |
| 47B | Natales | Natales | 3 | 2.666.640 | 12.000,0 | 1 | 2.666.640 | 1,0000 | 0 | No |
| 51 | Natales | — | 6 | 5.365.000 | 24.142,5 | — | — | — | — | — |
| 51A | — | Sin zona | — | — | — | 1 | 960.000 | — | — | — |
| 51B | — | Sin zona | — | — | — | 1 | 1.857.000 | — | — | — |
| 51C | — | Sin zona | — | — | — | 1 | 2.880.000 | — | — | — |
| 54A | Pta. Arenas | Pta. Arenas | 1 | 945.000 | 4.252,5 | 1 | 945.000 | 1,0000 | 0 | No |
| 9B | Butachauques | Butachauques | 10 | 11.063.807 | 43.795,1 | 5 | 14.593.908 | 0,7581 | −3.530.101 | No |

Archivo de salida: `salidas/verificacion/densidades/analisis_cruce/acs_2026_05_ds_prs.csv`.

### 4.2 ACS con sobre-capacidad potencial (límite PRS < peces autorizados DS)

Solo **1 ACS** presenta esta condición:

| acs | zona | peces_autorizados (DS) | peces_límite (PRS) | ratio DS/PRS | exceso (peces) |
|---|---|---:|---:|---:|---:|
| 17A | Hornopirén | 22.687.103 | 21.326.550 | 1,06 | +1.360.553 |

En los restantes 21 ACS con ambos valores, el límite PRS es igual o superior a los peces autorizados por DS.

### 4.3 Totales (ACS con ambos valores, 2026-05)

| Agregado | Valor |
|---|---:|
| Total peces autorizados DS (22 ACS) | 241.191.566 |
| Total peces límite PRS (26 ACS) | 330.887.524 |
| Ratio global DS / PRS | 0,7289 |

*Nota:* el total de PRS incluye ACS sin reporte DS (29, 51A/B/C), por lo que no es directamente comparable al total DS. El denominador del ratio global usa todos los ACS con límite PRS.

---

## 5. Análisis por titular/empresa — período 2026-05 (Tarea C)

Fuente: `ds_peces_biomasa_por_periodo_titular.csv`, 38 titulares.

### 5.1 Top 10 titulares por biomasa autorizada por ciclo

| Puesto | titular | n_centros | peces_autorizados | biomasa_ciclo_t (t) |
|---|---|---:|---:|---:|
| 1 | MOWI CHILE S.A. | 23 | 26.554.000 | 107.493,1 |
| 2 | EXPORTADORA LOS FIORDOS LTDA. | 50 | 30.574.766 | 101.498,3 |
| 3 | EMPRESAS AQUACHILE S.A. | 41 | 25.510.721 | 83.753,0 |
| 4 | MULTI X S.A. | 18 | 14.084.836 | 63.381,8 |
| 5 | AQUACHILE MAGALLANES SPA | 8 | 9.191.080 | 41.360,0 |
| 6 | SALMOCONCESIONES XI REGION S.A. | 10 | 11.400.000 | 35.460,0 |
| 7 | SALMONES CAMANCHACA S.A. | 6 | 7.621.494 | 34.296,7 |
| 8 | SALMONES ANTARTICA S.A. | 8 | 10.082.000 | 32.629,8 |
| 9 | INVERMAR S.A. | 7 | 8.141.000 | 32.039,3 |
| 10 | SALMONES BLUMAR S.A. | 8 | 7.061.600 | 31.777,2 |

Archivo de salida: `salidas/verificacion/densidades/analisis_cruce/titular_2026_05_ranking.csv`.

### 5.2 Concentración

| Métrica | Valor |
|---|---:|
| Biomasa total (38 titulares) | 892.382,80 t |
| Peces totales (38 titulares) | 241.191.566 |
| Top 3 titulares (biomasa) | 292.744,40 t = **32,80 %** del total |
| Top 5 titulares (biomasa) | 397.486,20 t = **44,54 %** del total |

---

## 6. Cambio entre períodos — 2025-11 vs 2026-05 (Tarea D)

Solo zonas presentes en ambos períodos (inner join, 9 zonas; se excluye "Sin zona" porque no tiene contraparte de exposición establecida y se analiza aparte en los resúmenes de periodo).

### 6.1 Variación % por zona

| zona_mf | peces 2025-11 | peces 2026-05 | var. peces % | biomasa 2025-11 | biomasa 2026-05 | var. biomasa % |
|---|---:|---:|---:|---:|---:|---:|
| Ayacara | 3.937.236 | 2.702.150 | −31,37 | 13.708,1 | 9.010,3 | −34,27 |
| Aysén | 35.649.439 | 19.386.000 | −45,62 | 144.815,2 | 71.285,0 | −50,78 |
| Chaulinec | 10.377.386 | 3.845.000 | −62,95 | 43.033,6 | 15.790,5 | −63,31 |
| Guaitecas | 13.978.134 | 15.272.530 | +9,26 | 46.647,6 | 65.846,4 | +41,16 |
| Moraleda | 22.383.740 | 44.346.805 | +98,12 | 87.239,0 | 149.582,1 | +71,46 |
| Natales | 8.100.000 | 14.110.200 | +74,20 | 36.450,0 | 63.496,0 | +74,20 |
| Pta. Arenas | 18.351.000 | 945.000 | −94,85 | 82.579,5 | 4.252,5 | −94,85 |
| Quellón | 18.196.305 | 3.550.656 | −80,49 | 66.823,2 | 14.536,9 | −78,25 |
| Sin zona | 32.171.936 | 48.698.182 | +51,37 | 113.332,6 | 167.925,4 | +48,17 |

Archivo de salida: `salidas/verificacion/densidades/analisis_cruce/cambio_periodos_por_zona.csv`.

### 6.2 PRS peces máx a sembrar (total)

| Período | peces_max_sembrar_total |
|---|---:|
| 2025-11 | 128.836.596 |
| 2026-05 | 152.207.542 |
| Variación % | **+18,14 %** |

---

## 7. Capacidad autorizada reportada vs capacidad real (todos los centros expuestos)

| Concepto | Valor | Origen / naturaleza |
|---|---|---|
| Centros expuestos totales (exposición, 20 zonas) | 1.052 | `exposicion_acs_zona.csv` (dato del dato) |
| Centros con informe DS (2026-05, 13 zonas con cruce) | 211 | cruce zona (dato del dato) |
| Centros expuestos sin informe DS (13 zonas) | 707 | diferencia (cálculo) |
| Ratio centros expuestos / centros con DS | 4,35 | cálculo |
| Biomasa autorizada reportada (DS, 13 zonas) | 892.382,80 t | `ds_..._zona.csv` (dato del dato) |
| Biomasa "real" de todos los centros expuestos | **No disponible** | los 789 centros sin DS no tienen peces ni biomasa declarada en los informes DS |

**Evidencia del dato vs inferencia razonada:**

- **Evidencia del dato:** la capacidad autorizada *reportada* cubre solo 211 de 1.052 centros expuestos (20,06 %) si se considera el universo de exposición, o 211 de 918 (22,98 %) restringido a las 13 zonas con cruce. Los 789 centros expuestos sin DS no tienen capacidad autorizada registrada en estos archivos.
- **Inferencia razonada (no calculada):** no se puede afirmar la biomasa real total de todos los centros expuestos porque faltan datos de peces/biomasa para los centros sin informe DS. Cualquier extrapolación (por ejemplo, aplicar la biomasa media por centro expuesto de los que sí tienen DS a los 789 restantes) sería una suposición no verificada por los datos y no se reporta como cifra.

---

## 8. Correlaciones y significancia

Todas las correlaciones se calcularon con `scipy.stats.pearsonr` sobre las 13 zonas que tienen tanto DS como exposición en 2026-05. No se aplicó corrección de comparaciones múltiples porque son 3 tests preespecificados; incluso sin corrección, ninguna alcanza p < 0,05.

| Par | r | p | n | IC 95 % de r* |
|---|---:|---:|---:|---:|
| biomasa_ciclo_t vs n_centros_salmon | 0,5116 | 0,0739 | 13 | [−0,06, 0,83] |
| biomasa_ciclo_t vs n_tend_anom_sig | 0,0584 | 0,8496 | 13 | [−0,53, 0,62] |
| peces_autorizados vs n_tend_anom_sig | 0,0533 | 0,8626 | 13 | [−0,53, 0,61] |

\*IC aproximado por transformación de Fisher; n=13 implica intervalos muy amplios. No se declara significación estadística para ninguno.

---

## 9. Limitaciones y declaraciones

1. **n pequeño para correlaciones:** n=13 zonas. Los p-valores son indicativos, no concluyentes.
2. **Zonas sin DS:** 7 de las 20 zonas exposicionadas no tienen reporte de DS en 2026-05. Su capacidad autorizada es desconocida a partir de estos datos.
3. **"Sin zona":** 68 centros con DS en 2026-05 no tienen zona_mf asignada (48,69 millones de peces, 167.925,4 t). No aparecen en el cruce de exposición ni en el orden norte-sur.
4. **3 códigos DS sin match:** 102281, 110938, 110752 no se vinculan a la tabla de centros; su zona y titular son desconocidas.
5. **1 duplicado contabilizado una vez:** 110928 (IT 271 y 272), mismo valor.
6. **No hay cifras [NO VERIFICADO] en este informe:** todos los números provienen de los CSV reales y fueron calculados con el script reproducible indicado. Las únicas afirmaciones no verificables numéricamente son las inferencias razonadas señaladas en la sección 7, que se distinguen explícitamente de la evidencia del dato.

---

## 10. Archivos de salida generados

Todos en `salidas/verificacion/densidades/analisis_cruce/`:

- `zona_2026_05_cruzado.csv` — tabla cruzada zona DS × exposición (2026-05)
- `acs_2026_05_ds_prs.csv` — cruzamiento DS vs PRS por ACS (2026-05)
- `titular_2026_05_ranking.csv` — ranking de titulares (2026-05)
- `cambio_periodos_por_zona.csv` — variación % entre 2025-11 y 2026-05 por zona
- `centros_sin_ds_por_zona.csv` — centros expuestos sin informe DS, por zona
- `INFORME_CRUCE_DS_EXPOSICION.md` — este informe

**Script reproducible:** `salidas/verificacion/densidades/analisis_ds_exposicion.py` (lee solo CSV de entrada, no modifica fuentes).
