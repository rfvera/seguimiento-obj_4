// =====================================================================
// ENTREGA JC — Sección: Capacidad productiva autorizada y exposición
// Insertar entre "== Interpretación del análisis por estación" y "= Conclusiones"
// en informe/informe_ambiental.typ
// =====================================================================

// ===== BLOQUE 1: Resumen ejecutivo =====
// Insertar este párrafo en "= Resumen ejecutivo", tras el párrafo de las seis
// tendencias significativas y antes de "= Área de estudio".

La capacidad productiva autorizada por los informes de densidad de siembra (DS) cubre solo una parte de los centros expuestos: de los 1.052 centros con registro de exposición en las 20 zonas, 211 tienen informe DS a mayo de 2026 (20,06 %) (salidas/verificacion/densidades/ds_cobertura_centros.csv; salidas/verificacion/densidades/analisis_ds_exposicion.py). En la cobertura centro × periodo (1.091 filas), 789 registros no declaran peces ni biomasa autorizada. La biomasa autorizada reportada asciende a 892.382,8 t por ciclo en 241.191.566 peces autorizados, concentrada en 13 de las 20 zonas. Esta cobertura parcial significa que el diagnóstico ambiental de varias zonas carece, por ahora, de la contraparte de capacidad autorizada.

// ===== BLOQUE 2: Nueva sección =====
// Insertar entre "== Interpretación del análisis por estación" y "= Conclusiones".

= Capacidad productiva autorizada y exposición

Esta sección cruza la capacidad productiva autorizada de los centros salmoneros con la exposición ambiental de las 20 zonas de macrofauna. La capacidad autorizada proviene de los informes de densidad de siembra (DS) y de porcentaje de reducción de siembra (PRS) del IFOP, procesados por DATA; la exposición es el número de centros de salmonicultura por zona y sus tendencias CTD significativas, calculadas en las secciones anteriores. El informe DS tiene dos periodos: noviembre de 2025 (181.696.396 peces, 693.889,4 t, 224 centros, 10 zonas) y mayo de 2026 (241.191.566 peces, 892.382,8 t, 279 centros, 13 zonas) (salidas/verificacion/densidades/ds_resumen_por_periodo.csv). Los informes PRS suman 77 (22 en 2025-11, 26 en 2026-05 y 29 en 2026-10); los 29 de octubre de 2026 coinciden con la auditoría oficial (salidas/verificacion/densidades/prs_validacion_oct2026.csv). El cruce se ejecuta con `salidas/verificacion/densidades/analisis_ds_exposicion.py` sobre los CSV de `salidas/verificacion/densidades/`; ningún archivo de origen .xlsx se modifica. Las cifras DS/PRS aún no figuran en `salidas/verificacion/cifras_informe.csv`, por lo que se citan directamente los CSV de densidades como fuente (VERITAS, 2026)#footnote[Fuentes y trazabilidad: todos los números de esta sección se extraen de los CSV bajo `salidas/verificacion/densidades/`, generados por `salidas/verificacion/densidades/analisis_ds_exposicion.py` (lectura de solo lectura; ningún archivo .xlsx se sobrescribe). Archivos clave: `ds_peces_biomasa_por_periodo_zona.csv`, `ds_peces_biomasa_por_periodo_acs.csv`, `ds_peces_biomasa_por_periodo_titular.csv`, `prs_resumen_por_periodo.csv`, `prs_limites_por_periodo_acs.csv`, `ds_cobertura_centros.csv`, `centros_salmon_acs_zona.csv`, `exposicion_acs_zona.csv`, `validacion_densidades.csv` y los CSV de cruce en `salidas/verificacion/densidades/analisis_cruce/`. La interpretación ecológica de zonas prioritarias se toma de `salidas/verificacion/interpretacion_ecologica_capacidad_exposicion.md` (GALATEA, 2026).]

== Capacidad autorizada por zona

Solo 13 de las 20 zonas de macrofauna tienen informe DS en el periodo 2026-05. El cuadro @tabla-ds-exposicion cruza, para esas 13 zonas, la capacidad autorizada (centros con DS, peces autorizados y biomasa de ciclo) con la exposición (centros expuestos, ACS y tendencias de anomalía significativas). Las ordenamos de norte a sur.

#cuadro(
  table(
    columns: (2.4cm, 1.4cm, 1.5cm, 1.1cm, 2.0cm, 1.8cm, 1.3cm, 1.4cm, 1.7cm),
    align: center,
    [Zona], [Centros DS], [Centros exp.], [ACS], [Peces autorizados], [Biomasa (t/ciclo)], [Tend. anom. sig.], [Exp. / DS], [% sin DS],
    [Hornopirén], [13], [36], [3], [14.383.174], [53.971,8], [0], [2,77], [63,89 %],
    [Butachauques], [7], [53], [4], [7.218.807], [28.004,6], [52], [7,57], [86,79 %],
    [Tenaun], [3], [28], [2], [3.500.000], [10.150,0], [0], [9,33], [89,29 %],
    [Ayacara], [3], [21], [4], [2.702.150], [9.010,3], [0], [7,00], [85,71 %],
    [Chaulinec], [3], [20], [3], [3.845.000], [15.790,5], [0], [6,67], [85,00 %],
    [Chiloé central], [32], [44], [3], [38.284.662], [141.793,1], [0], [1,38], [27,27 %],
    [Quellón], [2], [56], [4], [3.550.656], [14.536,9], [21], [28,00], [96,43 %],
    [Guaitecas], [19], [146], [8], [15.272.530], [65.846,4], [0], [7,68], [86,99 %],
    [Moraleda], [61], [196], [17], [44.346.805], [149.582,1], [6], [3,21], [68,88 %],
    [Puyuhuapi], [30], [40], [4], [24.948.400], [96.738,2], [44], [1,33], [25,00 %],
    [Aysén], [25], [187], [19], [19.386.000], [71.285,0], [40], [7,48], [86,63 %],
    [Natales], [12], [38], [10], [14.110.200], [63.496,0], [0], [3,17], [68,42 %],
    [Pta. Arenas], [1], [53], [11], [945.000], [4.252,5], [0], [53,00], [98,11 %],
  ) <tabla-ds-exposicion>,
  caption: [Capacidad autorizada (DS, 2026-05) y exposición por zona de macrofauna, orden norte-sur. Centros DS = centros con informe de densidad de siembra; Centros exp. = centros expuestos en la zona; Tend. anom. sig. = tendencias de anomalía significativas en la zona; Exp./DS = ratio centros expuestos por cada centro con DS; % sin DS = porcentaje de centros expuestos sin informe DS. Fuente: zona_2026_05_cruzado.csv, ds_peces_biomasa_por_periodo_zona.csv, exposicion_acs_zona.csv; script: analisis_ds_exposicion.py.],
)

Siete zonas expuestas no tienen informe DS en 2026-05: Chaitén, Desertores, Ancud, Chacao, Calbuco, Reloncaví y Estuario. Juntas concentran 134 centros expuestos sin capacidad reportada en este cruce (exposicion_acs_zona.csv). Calbuco y Chacao reportaron DS solo en 2025-11 (15 y 6 centros respectivamente), de modo que su cobertura es parcial y temporal (ds_peces_biomasa_por_periodo_zona.csv).

Criterio de conteo: los centros expuestos se toman de `exposicion_acs_zona.csv` (centros con registro CTD vinculado a zona_mf). La tabla completa de centros (`centros_salmon_acs_zona.csv`) da un centro más para Chiloé central (45 frente a 44), Tenaun (30 frente a 28) y Chacao (17 frente a 16); se conserva el criterio de `exposicion_acs_zona.csv` para que el cruce DS-exposición use un mismo universo por zona.

En las 13 zonas con cruce, la capacidad DS suma 192.493.384 peces autorizados y 724.457,4 t de biomasa por ciclo en 211 centros (calculado sobre ds_peces_biomasa_por_periodo_zona.csv). Añadiendo los 68 centros «Sin zona» (48.698.182 peces, 167.925,4 t) se recupera el total del periodo, 241.191.566 peces y 892.382,8 t. VERITAS verificó las sumas por periodo y advierte que el valor reportado 892.382,8 t usa redondeo por fila; la suma exacta da 892.382,7 t, diferencia de 0,1 t inmaterial (AUDITORIA_VERITAS_DENSIDADES_DS_PRS.md).

== Sobre-capacidad por ACS

Del cruce DS frente a PRS por área de concesión (ACS) a mayo de 2026, solo un ACS presenta sobre-capacidad potencial: 17A Hornopirén (zona Hornopirén), con 22.687.103 peces autorizados por DS frente a 21.326.550 de límite PRS (ratio 1,06; exceso +1.360.553 peces). En los otros 21 ACS con ambos valores, el límite PRS es igual o superior a los peces DS (salidas/verificacion/densidades/analisis_cruce/acs_2026_05_ds_prs.csv).

El ratio global de peces autorizados por DS frente al total de límites PRS es 0,7289 (241.191.566 peces DS frente a 330.887.524 peces límite en 26 ACS). El denominador incluye ACS sin reporte DS, por tanto el ratio no es directamente comparable a un balance zona por zona (salidas/verificacion/densidades/prs_resumen_por_periodo.csv; acs_2026_05_ds_prs.csv).

== Concentración por titular

Treinta y ocho titulares agrupan la capacidad autorizada a mayo de 2026. El top tres por biomasa de ciclo es MOWI CHILE S.A. (107.493,1 t; 23 centros; 26.554.000 peces), EXPORTADORA LOS FIORDOS LTDA. (101.498,3 t; 50 centros; 30.574.766 peces) y EMPRESAS AQUACHILE S.A. (83.753,0 t; 41 centros; 25.510.721 peces). Juntos suman 292.744,40 t, el 32,80 % de la biomasa total autorizada (892.382,80 t); el top cinco alcanza 397.486,20 t, el 44,54 % (salidas/verificacion/densidades/analisis_cruce/titular_2026_05_ranking.csv).

== Cambio entre períodos

Entre noviembre de 2025 y mayo de 2026, las zonas con informe en ambos periodos muestran variaciones marcadas: Moraleda sube sus peces autorizados un 98,12 % (22.383.740 a 44.346.805), Natales un 74,20 % (8.100.000 a 14.110.200), mientras Quellón los reduce un 80,49 % (18.196.305 a 3.550.656) y Pta. Arenas un 94,85 % (18.351.000 a 945.000) (salidas/verificacion/densidades/analisis_cruce/cambio_periodos_por_zona.csv).

El total de peces máximos a sembrar en informes PRS crece un 18,14 % entre 2025-11 y 2026-05 (128.836.596 a 152.207.542) (salidas/verificacion/densidades/prs_resumen_por_periodo.csv).

Inferencia razonada: las caídas de Quellón y Pta. Arenas sugieren reestructuración de centros o cambio de ciclo productivo más que una reducción real de la actividad; los datos de DS no distinguen entre ambas lecturas.

== Capacidad reportada vs capacidad real

Evidencia del dato: de los 1.052 centros con registro de exposición en las 20 zonas, 211 tienen informe DS en 2026-05 (20,06 %); dentro de las 13 zonas con cruce DS, son 211 centros de 918 expuestos (22,98 %). En la cobertura centro × periodo (1.091 filas en `ds_cobertura_centros.csv`), 789 registros no declaran peces ni biomasa autorizada.

La biomasa por ciclo se calcula como peces × peso cosecha (4,5 kg salmón Atlántico, 2,9 kg coho/trucha) dividido 1000 sobre 504 registros DS cruzados con la tabla de centros; 3 códigos no vinculan con la tabla (102281, 110938, 110752) y el duplicado 110928 se cuenta una vez (validacion_densidades.csv).

Inferencia razonada: la capacidad real de los centros sin DS no se puede calcular a partir de estos archivos; aplicarles la biomasa media por centro de los reportados sería una suposición no verificada, y no se presenta como cifra.

== Relación capacidad vs tendencias ambientales

Con 13 zonas que tienen tanto DS como exposición en 2026-05, calculamos correlaciones de Pearson y ninguna es significativa: biomasa frente a centros expuestos r=0,5116 (p=0,0739); biomasa frente a tendencias de anomalía significativas r=0,0584 (p=0,8496); peces autorizados frente a tendencias r=0,0533 (p=0,8626) (salidas/verificacion/densidades/analisis_cruce/zona_2026_05_cruzado.csv; `scipy.stats.pearsonr`). Con n=13 el test tiene baja potencia y los intervalos de confianza son amplios, por lo que no hay evidencia estadística de relación lineal entre la capacidad autorizada y la carga de tendencias ambientales.

GALATEA prioriza cinco zonas para monitoreo por combinar alta capacidad autorizada, alta exposición y tendencia CTD significativa: 1) Puyuhuapi (O2 de fondo más bajo del conjunto, 4,67 mg/L; 44 tendencias de anomalía; 24.948.400 peces autorizados en 2026-05), 2) Aysén (40 tendencias de anomalía; salinidad de fondo +0,41 PSU/año; 35.649.439 peces en 2025-11), 3) Moraleda (196 centros; 44.346.805 peces; O2 de fondo 6,46 mg/L), 4) Quellón (calentamiento de fondo +0,88 °C/año; 21 tendencias de anomalía; 18.196.305 peces en 2025-11) y 5) Butachauques (52 tendencias de anomalía; O2 en columna +0,98 ml/L/año a 2 a 7 m) (salidas/verificacion/interpretacion_ecologica_capacidad_exposicion.md).

Hipótesis: la ausencia de correlación significativa no descarta efectos locales bajo cada centro; las series de zona pueden ocultar variabilidad fina, y la capacidad autorizada es un techo administrativo, no una medida de carga orgánica efectiva en el agua.

== Limitaciones

- n pequeño: 13 zonas para las correlaciones; los p-valores son indicativos, no concluyentes.
- Siete zonas expuestas carecen de informe DS en 2026-05 (Chaitén, Desertores, Ancud, Chacao, Calbuco, Reloncaví, Estuario); su capacidad autorizada es desconocida desde estos datos.
- Sesenta y ocho centros con DS en 2026-05 no tienen zona_mf asignada («Sin zona»; 48.698.182 peces, 167.925,4 t) y quedan fuera del cruce de exposición.
- Tres códigos DS no vinculan con la tabla de centros (102281, 110938, 110752); su zona y titular son desconocidas.
- La biomasa por ciclo asume peso cosecha constante (4,5 kg y 2,9 kg) sin mortalidad, duración real de ciclo ni múltiples ciclos al año; es un techo teórico, no la carga real en el agua.
- El conteo de centros expuestos depende de la fuente: `exposicion_acs_zona.csv` frente a la tabla completa de centros difiere en un centro para Chiloé central, Tenaun y Chacao.

// ===== BLOQUE 3: Conclusiones =====
// Insertar en "= Conclusiones", tras el item 6 (párrafo de zonas con menor oxígeno).

7. La capacidad productiva autorizada reportada cubre solo una minoría de los centros expuestos: 211 de 1.052 (20,06 %) según el universo de exposición, y 789 de 1.091 registros de cobertura centro × periodo carecen de informe DS (salidas/verificacion/densidades/ds_cobertura_centros.csv). Para esos centros la presión productiva real sobre las zonas de macrofauna no es cuantificable con los datos actuales.

8. No hay evidencia estadística de relación lineal entre la capacidad autorizada por zona y el número de tendencias ambientales significativas (n=13; p mayor que 0,05 en los tres pares probados). La falta de correlación no descarta efectos locales, pero impide afirmar que mayor capacidad autorizada implique mayor cambio detectado por CTD (salidas/verificacion/densidades/analisis_cruce/zona_2026_05_cruzado.csv).

9. Las zonas prioritarias de monitoreo (Puyuhuapi, Aysén, Moraleda, Quellón y Butachauques) combinan alta capacidad autorizada, alta exposición y tendencias CTD significativas. Puyuhuapi concentra el mayor riesgo: el O2 de fondo más bajo del conjunto (4,67 mg/L) junto con 24.948.400 peces autorizados en 2026-05 (salidas/verificacion/interpretacion_ecologica_capacidad_exposicion.md).
