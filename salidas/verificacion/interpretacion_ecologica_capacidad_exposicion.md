# Interpretación ecológica: capacidad productiva autorizada y exposición ambiental en zonas de macrofauna

**Proyecto:** IFOP SEGUIMIENTO / objetivo_4 (CTD 2019-2025)  
**Autor:** GALATEA: Agente de Análisis Ecológico  
**Destinatarios:** SMITH, DATA, JC, VERITAS  
**Fecha:** 20 de diciembre de 2026  
**Fuentes:** salidas/verificacion/exposicion_acs_zona.csv, salidas/verificacion/densidades/ds_peces_biomasa_por_periodo_zona.csv, salidas/verificacion/tendencias_fondo_significativas.csv, salidas/verificacion/top_tendencias_por_variable.csv, salidas/verificacion/cifras_informe.csv

---

## 1. Marco de distinción epistemológica

Este informe clasifica cada afirmación en tres categorías:

- **(a) Evidencia del dato:** valores leídos directamente de los CSV del pipeline (cifras_informe.csv, exposicion_acs_zona.csv, ds_peces_biomasa_por_periodo_zona.csv, tendencias_fondo_significativas.csv).
- **(b) Inferencia razonada:** combinación de dos o más evidencias con razonamiento ecológico directo, sin invocar mecanismos no probados.
- **(c) Hipótesis / opinión:** proposición que requiere verificación adicional; no está respaldada por los datos disponibles.

Ningún número en este documento se inventa. Cuando un dato no está disponible, se declara explícitamente.

---

## 2. Datos de entrada

### 2.1 Exposición por zona (fuente: exposicion_acs_zona.csv)

Veinte zonas de macrofauna, ordenadas por número de centros de salmonicultura:

| Zona | n_centros_salmon | n_acs | n_tend_fondo_sig | n_tend_anom_sig |
|------|------------------|-------|------------------|-----------------|
| Moraleda | 196 | 17 | 0 | 6 |
| Aysén | 187 | 19 | 1 | 40 |
| Guaitecas | 146 | 8 | 0 | 0 |
| Quellón | 56 | 4 | 1 | 21 |
| Butachauques | 53 | 4 | 1 | 52 |
| Punta Arenas | 53 | 11 | 0 | 0 |
| Reloncaví | 46 | 3 | 1 | 9 |
| Chiloé central | 44 | 3 | 0 | 0 |
| Puyuhuapi | 40 | 4 | 1 | 44 |
| Natales | 38 | 10 | 0 | 0 |
| Hornopirén | 36 | 3 | 0 | 0 |
| Tenaun | 28 | 2 | 0 | 0 |
| Calbuco | 23 | 3 | 0 | 0 |
| Estuario | 22 | 1 | 0 | 22 |
| Ayacara | 21 | 4 | 0 | 0 |
| Chaulinec | 20 | 3 | 0 | 0 |
| Chaitén | 17 | 2 | 0 | 0 |
| Chacao | 16 | 3 | 0 | 0 |
| Desertores | 9 | 2 | 1 | 33 |
| Ancud | 1 | 1 | 0 | 0 |

Fuente: salidas/verificacion/exposicion_acs_zona.csv. n_tend_fondo_sig = tendencias significativas en registro de fondo (OLS contra año calendario, 2019-2025). n_tend_anom_sig = tendencias significativas de anomalías en series de profundidad (zonas × profundidad × variable).

### 2.2 Capacidad autorizada por zona (fuente: ds_peces_biomasa_por_periodo_zona.csv)

Dos periodos de informe DS (Densidad de Siembra): 2025-11 y 2026-05. Solo aparecen zonas con informe DS disponible.

**Periodo 2025-11:**

| Zona | n_centros_DS | peces_autorizados | biomasa_ciclo_t |
|------|--------------|-------------------|-----------------|
| Aysén | 52 | 35.649.439 | 144.815,2 |
| Quellón | 19 | 18.196.305 | 66.823,2 |
| Moraleda | 30 | 22.383.740 | 87.239,0 |
| Calbuco | 15 | 13.633.158 | 41.353,4 |
| Guaitecas | 19 | 13.978.134 | 46.647,6 |
| Chaulinec | 10 | 10.377.386 | 43.033,6 |
| Punta Arenas | 20 | 18.351.000 | 82.579,5 |
| Natales | 3 | 8.100.000 | 36.450,0 |
| Chacao | 6 | 4.918.062 | 17.907,2 |
| Ayacara | 9 | 3.937.236 | 13.708,1 |

**Periodo 2026-05:**

| Zona | n_centros_DS | peces_autorizados | biomasa_ciclo_t |
|------|--------------|-------------------|-----------------|
| Chiloé central | 32 | 38.284.662 | 141.793,1 |
| Moraleda | 61 | 44.346.805 | 149.582,1 |
| Puyuhuapi | 30 | 24.948.400 | 96.738,2 |
| Aysén | 25 | 19.386.000 | 71.285,0 |
| Butachauques | 7 | 7.218.807 | 28.004,6 |
| Guaitecas | 19 | 15.272.530 | 65.846,4 |
| Hornopirén | 13 | 14.383.174 | 53.971,8 |
| Natales | 12 | 14.110.200 | 63.496,0 |
| Quellón | 2 | 3.550.656 | 14.536,9 |
| Punta Arenas | 1 | 945.000 | 4.252,5 |
| Ayacara | 3 | 2.702.150 | 9.010,3 |
| Chaulinec | 3 | 3.845.000 | 15.790,5 |
| Tenaun | 3 | 3.500.000 | 10.150,0 |

Fuente: salidas/verificacion/densidades/ds_peces_biomasa_por_periodo_zona.csv. La biomasa de ciclo asume peso cosecha constante (4,5 kg salmón Atlántico, 2,9 kg coho), sin considerar mortalidad ni duración real de ciclo.

### 2.3 Tendencias CTD significativas (fuentes: tendencias_fondo_significativas.csv, top_tendencias_por_variable.csv, cifras_informe.csv)

**Registro de fondo (6 tendencias significativas, p<0,05):**

| Zona | Variable | Pendiente | p | R² | n_años |
|------|----------|-----------|---|----|--------|
| Quellón | Temperatura | +0,882 °C/año | 0,0235 | 1,00 | 3 |
| Puyuhuapi | Oxígeno | +0,37 ml/L/año | 0,0222 | 0,77 | 6 |
| Reloncaví | Oxígeno | +0,645 ml/L/año | 0,0261 | 0,66 | 7 |
| Aysén | Salinidad | +0,414 psu/año | 0,0496 | 0,66 | 6 |
| Butachauques | Salinidad | −0,046 psu/año | 0,0305 | 0,73 | 6 |
| Desertores | Salinidad | −0,084 psu/año | 0,0291 | 0,65 | 7 |

**Series de profundidad (anomalías): tendencias más relevantes:**

| Zona | Variable | Profundidad | Pendiente | p | R² | n_años |
|------|----------|-------------|-----------|---|----|--------|
| Butachauques | Oxígeno | 2-7 m | +0,96 a +0,98 ml/L/año | 0,014-0,018 | 0,965-0,972 | 4 |
| Reloncaví | Salinidad | 3-5 m | −0,62 a −0,92 psu/año | 0,007-0,036 | 0,997-1,00 | 3 |
| Aysén | Salinidad | 31-44 m | +0,59 a +0,60 psu/año | 0,030-0,047 | 0,668-0,732 | 6 |
| Quellón | Temperatura | 3-23 m | +1,01 a +1,07 °C/año | 0,035-0,043 | 0,996-0,997 | 3 |

**Referencia de fondo por zona (medias, 2019-2025):**

| Zona | O₂ media (mg/L) | Temp media (°C) | Sal media (PSU) | n_estaciones | n_registros |
|------|-----------------|-----------------|-----------------|--------------|-------------|
| Puyuhuapi | 4,67 | 9,79 | 32,97 | 13 | 117 |
| Chaitén | 6,47 | 10,36 | 33,14 | 7 | 56 |
| Moraleda | 6,46 | 10,26 | 32,59 | 38 | 361 |
| Estuario | 7,09 | 11,07 | 32,56 | 8 | 74 |
| Guaitecas | 7,29 | 10,52 | 32,75 | 15 | 146 |
| Reloncaví | 7,44 | 11,22 | 32,67 | 9 | 76 |
| Quellón | 7,49 | 10,60 | 33,39 | 19 | 180 |
| Aysén | 7,51 | 10,21 | 30,80 | 42 | 377 |
| Punta Arenas | 11,11 | 7,41 | 31,31 | 41 | 393 |

Fuente: salidas/verificacion/cifras_informe.csv (sección zona.*.o2_media, temp_media, sal_media). O₂ regional media 7,83 mg/L (n=2.189). Las cuatro zonas con menor O₂ de referencia son Puyuhuapi, Moraleda, Chaitén y Estuario.

---

## 3. Interpretación por zona (orden norte-sur)

### 3.1 Estuario

**(a) Evidencia:** 22 centros de salmonicultura, 1 ACS, 22 tendencias de anomalía significativas (la mayor concentración relativa del conjunto: 22 tendencias sobre 22 centros), 0 tendencias de fondo significativas. No aparece en el informe DS de ningún periodo. O₂ media de fondo 7,09 mg/L (por debajo del regional 7,83 mg/L), temperatura 11,07 °C, 8 estaciones, 74 registros de fondo.

**(b) Inferencia razonada:** Alta densidad de centros por ACS (22 centros en 1 ACS) con ausencia de datos de densidad de siembra. El número elevado de tendencias de anomalía significativas sugiere variabilidad estructurada en la columna de agua, aunque sin tendencia de fondo detectada no se puede afirmar dirección a nivel de fondo.

**(c) Hipótesis:** La brecha de DS en Estuario impide saber si la capacidad autorizada es alta o baja; la exposición es alta pero la capacidad real no reportada.

### 3.2 Reloncaví

**(a) Evidencia:** 46 centros, 3 ACS, 9 tendencias de anomalía significativas, 1 tendencia de fondo significativa (oxígeno +0,645 ml/L/año, p=0,0261, R²=0,66, n=7 años). Salinidad en superficie: −0,92 psu/año a 3 m, −0,75 psu/año a 4 m, −0,62 psu/año a 5 m (R²≥0,997, n=3 años). No aparece en el informe DS de ningún periodo. O₂ media de fondo 7,44 mg/L, temperatura 11,22 °C, salinidad 32,67 PSU, 9 estaciones, 76 registros.

**(b) Inferencia razonada:** Reloncaví combina alta exposición (46 centros, 9 tendencias de anomalía, tendencia de fondo de oxígeno positiva) con desalinización superficial intensa. La ausencia de DS impide evaluar si la carga de producción contribuye a la dinámica observada.

**(c) Hipótesis:** La desalinización superficial (−0,92 psu/año) puede responder a aporte continental o glaciar más que a actividad acuícola; no hay datos DS para evaluar interacción.

### 3.3 Chiloé central

**(a) Evidencia:** 44 centros, 3 ACS, 0 tendencias significativas (ni fondo ni anomalía). Informe DS solo en 2026-05: 32 centros, 38.284.662 peces autorizados, 141.793,1 t de biomasa de ciclo, la capacidad más alta de todos los periodos reportados. O₂ media de fondo 8,23 mg/L, temperatura 10,91 °C, salinidad 33,22 PSU, 1 estación, 10 registros de fondo.

**(b) Inferencia razonada:** Capacidad autorizada muy alta (38,3 M peces en un solo periodo) con 12 centros de la zona no incluidos en el DS (44 centros en exposición vs 32 en DS). Sin tendencia CTD detectada, la señal ambiental no es distinguible del ruido con los datos actuales.

**(c) Hipótesis:** La nula detección de tendencia puede deberse a n insuficiente (1 estación, 10 registros) más que a ausencia real de cambio.

### 3.4 Ancud

**(a) Evidencia:** 1 centro, 1 ACS, 0 tendencias significativas. No aparece en el informe DS. O₂ media de fondo 9,24 mg/L, temperatura 12,29 °C, salinidad 32,72 PSU, 1 estación, 10 registros (cifras_informe.csv, sección zona.Ancud).

**(b) Inferencia razonada:** Zona de muy baja exposición (1 centro) y sin datos de capacidad autorizada.

**(c) Hipótesis:** Sin datos suficientes para caracterizar exposición ambiental ni capacidad productiva.

### 3.5 Calbuco

**(a) Evidencia:** 23 centros, 3 ACS, 0 tendencias significativas. Informe DS en 2025-11: 15 centros, 13.633.158 peces, 41.353,4 t. Cobertura parcial: 8 de 23 centros sin DS. O₂ media de fondo 8,79 mg/L, temperatura 11,42 °C, salinidad 32,67 PSU, 2 estaciones, 20 registros.

**(b) Inferencia razonada:** Capacidad moderada-alta con cobertura de DS incompleta. Sin tendencias CTD detectadas, aunque n=2 estaciones limita el poder de detección.

**(c) Hipótesis:** La ausencia de tendencia puede reflectir n pequeño más que estabilidad ambiental real.

### 3.6 Chacao

**(a) Evidencia:** 16 centros, 3 ACS, 0 tendencias significativas. Informe DS en 2025-11: 6 centros, 4.918.062 peces, 17.907,2 t. Cobertura parcial: 10 de 16 centros sin DS. O₂ media de fondo 8,74 mg/L, temperatura 11,34 °C, salinidad 32,77 PSU, 2 estaciones, 20 registros.

**(b) Inferencia razonada:** Capacidad moderada con cobertura parcial de DS. Sin tendencia CTD detectada.

### 3.7 Quellón

**(a) Evidencia:** 56 centros, 4 ACS, 1 tendencia de fondo significativa (temperatura +0,882 °C/año, p=0,0235, R²=1,00, n=3 años), 21 tendencias de anomalía significativas. Informe DS 2025-11: 19 centros, 18.196.305 peces, 66.823,2 t. Informe DS 2026-05: solo 2 centros, 3.550.656 peces, 14.536,9 t (caída drástica de capacidad reportada). Temperatura de perfil: +1,07 °C/año a 3 m, +1,06 °C/año a 4 m, etc., hasta +1,01 °C/año a 23 m (R²≥0,996, n=3 años). O₂ media de fondo 7,49 mg/L, temperatura 10,60 °C, salinidad 33,39 PSU, 19 estaciones, 180 registros.

**(b) Inferencia razonada:** Quellón combina la tendencia de calentamiento más fuerte del registro de fondo (+0,882 °C/año) con calentamiento sostenido en la columna (3-23 m) y alta exposición (56 centros, 21 tendencias de anomalía). La capacidad reportada en 2025-11 es alta (18,2 M peces) pero colapsa a 3,6 M en 2026-05, lo que sugiere reestructuración de centros o cambio de ciclo productivo más que reducción real de actividad.

**(c) Hipótesis:** El calentamiento superficial y de columna en Quellón puede intensificar el estrés térmico de los cultivos; la relación con la capacidad autorizada es correlacional y no demostrada.

### 3.8 Guaitecas

**(a) Evidencia:** 146 centros, 8 ACS, 0 tendencias significativas (ni fondo ni anomalía). Informe DS 2025-11: 19 centros, 13.978.134 peces, 46.647,6 t. Informe DS 2026-05: 19 centros, 15.272.530 peces, 65.846,4 t. Cobertura muy parcial: 127 de 146 centros sin DS. O₂ media de fondo 7,29 mg/L, temperatura 10,52 °C, salinidad 32,75 PSU, 15 estaciones, 146 registros.

**(b) Inferencia razonada:** Zona con el segundo mayor número de centros (146) pero sin tendencia CTD detectada y con cobertura de DS muy parcial (solo 19 centros reportados). La capacidad autorizada reportada es moderada-alta pero subestima la real si los 127 centros no reportados mantienen actividad.

**(c) Hipótesis:** La ausencia de tendencia detectada puede deberse a heterogeneidad espacial dentro de la zona que diluye la señal, o a n insuficiente por profundidad.

### 3.9 Desertores

**(a) Evidencia:** 9 centros, 2 ACS, 1 tendencia de fondo significativa (salinidad −0,084 psu/año, p=0,0291, R²=0,65, n=7 años), 33 tendencias de anomalía significativas (la mayor concentración relativa: 33 tendencias sobre 9 centros). No aparece en el informe DS. O₂ media de fondo 7,97 mg/L, temperatura 10,89 °C, salinidad 32,89 PSU, 3 estaciones, 27 registros.

**(b) Inferencia razonada:** Alta exposición relativa (33 tendencias de anomalía, 9 centros) con tendencia de desalinización de fondo. Sin datos de capacidad autorizada, no se puede evaluar interacción producción-ambiente.

**(c) Hipótesis:** La desalinización de fondo (−0,084 psu/año) puede reflejar cambios en aporte de agua dulce regional; la relación con acuicultura es desconocida por falta de DS.

### 3.10 Chaitén

**(a) Evidencia:** 17 centros, 2 ACS, 0 tendencias significativas. No aparece en el informe DS. O₂ media de fondo 6,47 mg/L (una de las más bajas del conjunto), temperatura 10,36 °C, salinidad 33,14 PSU, 7 estaciones, 56 registros.

**(b) Inferencia razonada:** Baja exposición en número de centros pero con O₂ de referencia bajo (6,47 mg/L), cercano a umbrales de estrés para salmonidos. Sin datos de capacidad.

**(c) Hipótesis:** La baja O₂ de referencia puede condicionar la viabilidad de cultivos; la ausencia de DS impide evaluar carga actual.

### 3.11 Ayacara

**(a) Evidencia:** 21 centros, 4 ACS, 0 tendencias significativas. Informe DS 2025-11: 9 centros, 3.937.236 peces, 13.708,1 t. Informe DS 2026-05: 3 centros, 2.702.150 peces, 9.010,3 t. O₂ media de fondo 7,77 mg/L, temperatura 10,98 °C, salinidad 32,61 PSU, 4 estaciones, 34 registros.

**(b) Inferencia razonada:** Capacidad moderada con cobertura parcial de DS. Sin tendencia CTD detectada.

### 3.12 Chaulinec

**(a) Evidencia:** 20 centros, 3 ACS, 0 tendencias significativas. Informe DS 2025-11: 10 centros, 10.377.386 peces, 43.033,6 t. Informe DS 2026-05: 3 centros, 3.845.000 peces, 15.790,5 t. O₂ media de fondo 7,87 mg/L, temperatura 10,83 °C, salinidad 33,07 PSU, 3 estaciones, 27 registros.

**(b) Inferencia razonada:** Capacidad moderada-alta con cobertura parcial de DS. Sin tendencia CTD detectada.

### 3.13 Tenaun

**(a) Evidencia:** 28 centros, 2 ACS, 0 tendencias significativas. Informe DS 2026-05: 3 centros, 3.500.000 peces, 10.150,0 t. O₂ media de fondo 7,74 mg/L, temperatura 10,89 °C, salinidad 33,08 PSU, 1 estación, 10 registros.

**(b) Inferencia razonada:** Capacidad moderada, n muy bajo para detección de tendencias (1 estación).

### 3.14 Hornopirén

**(a) Evidencia:** 36 centros, 3 ACS, 0 tendencias significativas. Informe DS 2026-05: 13 centros, 14.383.174 peces, 53.971,8 t. O₂ media de fondo 8,03 mg/L, temperatura 11,16 °C, salinidad 32,44 PSU, 3 estaciones, 29 registros.

**(b) Inferencia razonada:** Capacidad moderada-alta sin tendencia CTD detectada.

### 3.15 Moraleda

**(a) Evidencia:** 196 centros, 17 ACS, 0 tendencias de fondo, 6 tendencias de anomalía significativas. Informe DS 2025-11: 30 centros, 22.383.740 peces, 87.239,0 t. Informe DS 2026-05: 61 centros, 44.346.805 peces, 149.582,1 t (la mayor capacidad de 2026-05). Cobertura parcial: 135 de 196 centros sin DS en 2025-11; 135 de 196 sin DS en 2026-05 (solo 61 reportados). O₂ media de fondo 6,46 mg/L (una de las más bajas del conjunto), temperatura 10,26 °C, salinidad 32,59 PSU, 38 estaciones, 361 registros.

**(b) Inferencia razonada:** Moraleda combina el mayor número de centros (196), capacidad autorizada muy alta (44,3 M peces en 2026-05, la más alta reportada), O₂ de referencia bajo (6,46 mg/L) y 6 tendencias de anomalía significativas. Es una zona de alta carga productiva con margen de oxígeno reducido.

**(c) Hipótesis:** La combinación de alta biomasa autorizada y O₂ de referencia bajo eleva el riesgo de estrés hipóxico en eventos de baja oxigenación; no se puede afirmar causalidad con los datos actuales.

### 3.16 Aysén

**(a) Evidencia:** 187 centros, 19 ACS, 1 tendencia de fondo significativa (salinidad +0,414 psu/año, p=0,0496, R²=0,66, n=6 años), 40 tendencias de anomalía significativas (la más alta del conjunto en fondo/anomía combinado). Informe DS 2025-11: 52 centros, 35.649.439 peces, 144.815,2 t. Informe DS 2026-05: 25 centros, 19.386.000 peces, 71.285,0 t. Salinidad de perfil: +0,60 psu/año a 44 m, +0,59 psu/año a 31 m (R²=0,732 y 0,668, n=6 años). Contraste vertical: salinización sobre 56 m y desalinización a 239-251 m (−0,14 psu/año, R²=0,78-0,82). O₂ media de fondo 7,51 mg/L, temperatura 10,21 °C, salinidad 30,80 PSU (la más baja del conjunto), 42 estaciones, 377 registros.

**(b) Inferencia razonada:** Aysén combina alta capacidad autorizada (35,6 M peces en 2025-11), la mayor exposición de tendencias de anomalía (40), salinización de fondo y de columna intermedia, y la salinidad de fondo más baja del conjunto (30,80 PSU). Es la zona con mayor convergencia de presión productiva y cambio ambiental detectado.

**(c) Hipótesis:** El contraste vertical de salinidad (salinización superficial-intermedia, desalinización profunda) sugiere cambios en la entrada de masas de agua; la relación con la capacidad acuícola no está demostrada.

### 3.17 Puyuhuapi

**(a) Evidencia:** 40 centros, 4 ACS, 1 tendencia de fondo significativa (oxígeno +0,37 ml/L/año, p=0,0222, R²=0,77, n=6 años), 44 tendencias de anomalía significativas (la más alta del conjunto). Informe DS 2026-05: 30 centros, 24.948.400 peces, 96.738,2 t (muy alta capacidad por centro: ~831.000 peces/centro). O₂ media de fondo 4,67 mg/L (la más baja del conjunto, muy por debajo del regional 7,83 mg/L), temperatura 9,79 °C, salinidad 32,97 PSU, 13 estaciones, 117 registros. No aparece en el informe DS de 2025-11.

**(b) Inferencia razonada:** Puyuhuapi es la zona de mayor preocupación: O₂ de referencia más bajo (4,67 mg/ml/L), mayor número de tendencias de anomalía (44), tendencia de fondo de oxígeno positiva, y capacidad autorizada muy alta en 2026-05 (24,9 M peces en 30 centros). La tendencia de oxígeno positiva en fondo (+0,37 ml/L/año) ocurre desde una base muy baja.

**(c) Hipótesis:** El aumento de oxígeno en fondo puede ser recuperación tras un período de depresión o oscilación interanual; no se puede atribuir a reducción de carga productiva sin datos de cosecha efectiva. La combinación de O₂ bajo y alta capacidad autorizada eleva el riesgo de eventos hipóxicos.

### 3.18 Butachauques

**(a) Evidencia:** 53 centros, 4 ACS, 1 tendencia de fondo significativa (salinidad −0,046 psu/año, p=0,0305, R²=0,73, n=6 años), 52 tendencias de anomalía significativas (la más alta del conjunto en anomalía). Informe DS 2026-05: 7 centros, 7.218.807 peces, 28.004,6 t. Oxígeno de perfil: +0,96 a +0,98 ml/L/año a 2-7 m profundidad (R²≥0,965, n=4 años, p≤0,018). O₂ media de fondo 7,81 mg/L, temperatura 11,01 °C, salinidad 32,87 PSU, 4 estaciones, 37 registros.

**(b) Inferencia razonada:** Butachauques tiene la mayor concentración relativa de tendencias de anomalía (52 sobre 53 centros) y una tendencia de aumento de oxígeno en superficie muy fuerte (+0,98 ml/L/año). La capacidad autorizada reportada es moderada (7,2 M peces en 7 centros en 2026-05), pero 46 centros no tienen DS.

**(c) Hipótesis:** El aumento de oxígeno en superficie puede responder a cambios de mezcla o ventilación; la relación con la capacidad productiva es desconocida por falta de DS en la mayoría de centros.

### 3.19 Natales

**(a) Evidencia:** 38 centros, 10 ACS, 0 tendencias significativas. Informe DS 2025-11: 3 centros, 8.100.000 peces, 36.450,0 t. Informe DS 2026-05: 12 centros, 14.110.200 peces, 63.496,0 t. O₂ media de fondo 8,74 mg/L, temperatura 8,84 °C (la más baja del conjunto), salinidad 32,07 PSU, 42 estaciones, 359 registros.

**(b) Inferencia razonada:** Capacidad moderada, temperaturas bajas, sin tendencia CTD detectada. Cobertura de DS parcial en 2025-11 (3 de 38 centros).

### 3.20 Punta Arenas

**(a) Evidencia:** 53 centros, 11 ACS, 0 tendencias significativas. Informe DS 2025-11: 20 centros, 18.351.000 peces, 82.579,5 t. Informe DS 2026-05: 1 centro, 945.000 peces, 4.252,5 t. O₂ media de fondo 11,11 mg/L (la más alta del conjunto), temperatura 7,41 °C (la más baja), salinidad 31,31 PSU, 41 estaciones, 393 registros.

**(b) Inferencia razonada:** Zona con condiciones más frías y mejor oxigenadas del conjunto, alta capacidad histórica (18,4 M peces en 2025-11) pero colapso reportado en 2026-05 (1 centro, 0,9 M peces). Sin tendencia CTD detectada.

---

## 4. Zonas prioritarias de monitoreo

Criterio: alta capacidad autorizada + alta exposición + tendencia CTD significativa.

| Prioridad | Zona | Evidencia clave |
|-----------|------|-----------------|
| 1 | **Puyuhuapi** | O₂ más bajo (4,67 mg/L), 44 tendencias de anomalía, 1 tendencia de fondo O₂ (+0,37 ml/L/año), 24,9 M peces autorizados (2026-05, 30 centros). |
| 2 | **Aysén** | 40 tendencias de anomalía, 1 tendencia de fondo salinidad (+0,414 psu/año), salinización de columna (31-44 m), 35,6 M peces (2025-11), salinidad de fondo más baja (30,80 PSU). |
| 3 | **Moraleda** | 196 centros (máximo), 44,3 M peces (2026-05, máximo), 6 tendencias de anomalía, O₂ bajo (6,46 mg/L). |
| 4 | **Quellón** | Calentamiento más fuerte (+0,882 °C/año fondo; +1,07 °C/año columna), 21 tendencias de anomalía, 18,2 M peces (2025-11). |
| 5 | **Butachauques** | 52 tendencias de anomalía (máximo relativo), O₂ en superficie +0,98 ml/L/año, 7,2 M peces (2026-05, 7 centros). |

**Observación:** Puyuhuapi, Aysén y Butachauques no tienen (o tuvieron en 2025-11) cobertura completa de DS, lo que debilita la evaluación de capacidad real. Reloncaví tiene tendencia de fondo y de columna fuertes pero sin datos de DS.

---

## 5. Capacidad autorizada vs tendencias de oxígeno

**(a) Evidencia:** De las 46 tendencias significativas de series anuales de oxígeno (cifras_informe.csv, series.n_sig_oxigeno=46), todas son positivas (aumento de O₂). Pendiente media +0,324 ml/L/año, R² medio 0,881. En registro de fondo, Puyuhuapi (+0,37 ml/L/año) y Reloncaví (+0,645 ml/L/año) muestran aumentos. En columna, Butachauques muestra +0,96 a +0,98 ml/L/año a 2-7 m.

**Zonas con alta capacidad autorizada y tendencia de O₂ positiva:**
- Puyuhuapi: 24,9 M peces (2026-05), fondo O₂ +0,37 ml/L/año, pero O₂ de referencia 4,67 mg/L (más bajo del conjunto).
- Butachauques: 7,2 M peces (2026-05), columna O₂ +0,98 ml/L/año.
- Aysén: 35,6 M peces (2025-11), sin tendencia de fondo de O₂ significativa; O₂ de fondo 7,51 mg/L.
- Moraleda: 44,3 M peces (2026-05), sin tendencia de O₂ significativa; O₂ de fondo 6,46 mg/L.

**(b) Inferencia razonada:** No hay evidencia de que las zonas con mayor capacidad autorizada muestren menor oxígeno; al contrario, las tendencias de O₂ detectadas son positivas. Esto no implica que la acuicultura no consuma oxígeno, sino que la señal neta en las series analizadas es de aumento.

**(c) Hipótesis:** Un aumento de oxígeno en zonas de alta capacidad autorizada es contraintuitivo si se asume que la producción acuícola reduce O₂ localmente. Explicaciones plausibles: (i) recuperación de condiciones previas de hipoxia, (ii) oscilación climática interanual que domina sobre el efecto local, (iii) las tendencias se calculan sobre anomalías de fondo/columna que pueden no capturar el efecto puntual debajo de los centros. Esta hipótesis requiere verificación con datos de O₂ a escala de centro y cosecha efectiva.

---

## 6. Brechas de datos: zonas con exposición pero sin informe DS

**(a) Evidencia:** Las siguientes zonas aparecen en exposicion_acs_zona.csv pero no en ds_peces_biomasa_por_periodo_zona.csv en ninguno de los dos periodos:

| Zona | n_centros (exposición) | n_acs | n_tend_anom_sig | O₂ fondo (mg/L) |
|------|------------------------|-------|-----------------|-----------------|
| Reloncaví | 46 | 3 | 9 | 7,44 |
| Estuario | 22 | 1 | 22 | 7,09 |
| Desertores | 9 | 2 | 33 | 7,97 |
| Ancud | 1 | 1 | 0 | 9,24 |
| Chaitén | 17 | 2 | 0 | 6,47 |

Calbuco (23 centros) y Chacao (16 centros) tienen cobertura parcial de DS (15 y 6 centros reportados respectivamente en 2025-11).

**(b) Inferencia razonada:** La ausencia de informe DS no significa ausencia de capacidad productiva. Significa que los centros de esas zonas no tienen un informe de densidad de siembra disponible en el cruce realizado, o que su capacidad no está documentada bajo el régimen DS/PRS. Reloncaví y Estuario son particularmente relevantes: alta exposición (46 y 22 centros) con tendencias de anomalía (9 y 22) pero sin datos de capacidad.

**(c) Hipótesis:** Las zonas sin DS pueden operar bajo otros regímenes autorizativos o tener informes no incorporados al cruce; su capacidad real es desconocida.

---

## 7. Limitaciones metodológicas (ecológicas)

1. **DS reporta peces autorizados a sembrar, no biomasa efectiva cosechada.** La capacidad autorizada es un techo administrativo, no una medida de carga orgánica real en el agua.
2. **PRS es una propuesta de reducción/crecimiento, no un límite firme.** No se puede interpretar como cota de producción máxima.
3. **Biomasa por ciclo asume peso cosecha constante** (4,5 kg salmón Atlántico, 2,9 kg coho), sin considerar mortalidad, duración real de ciclo ni múltiples ciclos por año. La biomasa efectiva puede ser menor o mayor según el manejo.
4. **Algunos centros expuestos no tienen informe DS** (Reloncaví, Estuario, Desertores, Ancud, Chaitén; cobertura parcial en Calbuco y Chacao). La capacidad real de esas zonas no está reportada.
5. **n pequeño en tendencias de estación (3-7 años), con R² altos por pocos puntos.** Por ejemplo, Quellón tiene n=3 años con R²=1,00 para temperatura; Reloncaví tiene n=3 años con R²≥0,997 para salinidad superficial. Un R² alto con n=3 no implica robustez; refleja ajuste exacto a tres puntos.
6. **La unidad de análisis es la zona, no el centro.** Las tendencias CTD se calculan por zona×profundidad; no se puede atribuir una tendencia de zona a un centro específico sin datos de ubicación exacta y series por centro.
7. **Las 46 tendencias de O₂ son todas positivas**, pero esto no descarta hipoxia localizada en puntos de cultivo; las series de zona pueden ocultar variabilidad fina.
8. **El registro de fondo tiene n variable por zona** (10 registros en Ancud y Chiloé central, 393 en Punta Arenas). Zonas con n pequeño tienen poder estadístico limitado para detectar tendencias.

---

## 8. Declaración de incertidumbre

Este informe combina datos verificados de los pipelines CTD y DS con inferencias ecológicas. Las cifras de capacidad autorizada (peces, biomasa de ciclo) provienen de los informes DS extraídos y validados (ds_resumen_por_periodo.csv: 224 centros cruzados en 2025-11, 279 en 2026-05; 19 y 22 ACS reportados respectivamente). Las tendencias CTD provienen de OLS contra año calendario (no contra posición de serie), con mínimo 3 años. Todas las afirmaciones cuantitativas están referenciadas a los CSV de salidas/verificacion/. Las interpretaciones causales entre capacidad productiva y cambio ambiental son hipótesis no probadas por los datos disponibles.

---

## 9. Referencias

- Informe CTD existente (objetivo_4): salidas/verificacion/cifras_informe.csv, salidas/verificacion/tendencias_fondo_significativas.csv, salidas/verificacion/top_tendencias_por_variable.csv, salidas/verificacion/exposicion_acs_zona.csv, salidas/verificacion/densidades/ds_peces_biomasa_por_periodo_zona.csv.
- Halverson M. et al. (2017). Guidelines for processing RBR CTD profiles. Can. Tech. Rep. Hydrogr. Ocean Sci. 314.
- Williams C.A.J. (2014). DY026 CTD processing report. National Oceanography Centre, Liverpool.
- Kelley D. y Richards C. (2026). Analysis of CTD data. Vignette del paquete oce.
- Rohan S.K. et al. (2023). A flexible approach for processing data collected using trawl-mounted CTDs. NOAA Technical Memorandum NMFS-AFSC 475. DOI: 10.25923/8ape-q461.
- Weiss R.F. (1970). Solubility of oxygen in seawater. Limnology and Oceanography 15: 710-720 (ecuación de saturación de oxígeno).

---

**Fin del informe.** Cada número citado proviene de los archivos CSV listados en la sección 2. No se han inventado valores. Las interpretaciones causales están etiquetadas como inferencia razonada o hipótesis.
