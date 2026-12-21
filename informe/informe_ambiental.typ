#set page(
  paper: "a4",
  margin: (top: 3cm, bottom: 2.5cm, left: 2cm, right: 2cm),
  numbering: "1",
  number-align: center,
)

// ---------- ENCABEZADO Y PIE INSTITUCIONAL IFOP ----------
#set page(
  header: [
    #set align(center)
    #set text(size: 8pt)
    #set par(leading: 1.2em, spacing: 4pt)
    #image("imagenes/logo_ifop_2.png", height: 0.4cm) \
    INSTITUTO DE FOMENTO PESQUERO / DIVISIÓN INVESTIGACIÓN EN ACUICULTURA / DEPARTAMENTO DE MEDIO AMBIENTE \
    PUERTO MONTT, CHILE
  ],
  footer: [
    #set align(center)
    #set text(size: 8pt)
    #set par(leading: 1.2em, spacing: 4pt)
    PROGRAMA DE SEGUIMIENTO AMBIENTAL DE LOS ECOSISTEMAS CON ACUICULTURA, OBJETIVO 4 (2019–2025) \
    #context counter(page).display()
  ],
)

// ---------- ESTILO DE TEXTO ----------
#set text(
  size: 12pt,
  font: "Roboto",
  lang: "es",
)

#set par(justify: true, leading: 1.1em, spacing: 16pt, first-line-indent: 0pt)

// ---------- ESTILO DE ENCABEZADOS ----------
#set heading(numbering: "1.", supplement: auto)
#show heading.where(level: 1): set text(size: 14pt, weight: "bold")
#show heading.where(level: 2): set text(size: 12pt, weight: "bold")
#show heading.where(level: 1): it => [#it #v(1.2em)]
#show heading.where(level: 2): it => [#it #v(0.8em)]

// ---------- COLORES ----------
#let darkred = rgb("#8b0000")
#let blue = rgb("#0000ff")
#show ref: set text(fill: blue)
#show link: set text(fill: blue)

// ---------- FUNCIONES AUXILIARES ----------
#let cuadro(body, caption: none) = figure(
  text(size: 9.5pt, body),
  caption: caption,
  kind: table,
  supplement: [Cuadro],
)

#let mapa(body, caption: none) = figure(
  body,
  caption: caption,
  kind: image,
  supplement: [Mapa],
)

#let figura(body, caption: none) = figure(
  body,
  caption: caption,
  kind: image,
  supplement: [Figura],
)

// ============ PORTADA ============
#page(
  paper: "a4",
  margin: 0cm,
  header: none,
  footer: none,
  background: image("imagenes/portada.png", width: 100%, height: 100%, fit: "cover")
)[
  #include "formato/portada.typ"
]

// ============ CRÉDITOS ============
#page(
  paper: "a4",
  margin: (x: 2cm, y: 2cm),
  header: none,
  footer: none,
  numbering: none,
)[
  #include "formato/creditos.typ"
]

#counter(page).update(1)

// ============ ÍNDICES ============
#pagebreak()
#outline(title: "Índice de contenidos", target: heading, depth: 2)
#pagebreak()
#outline(title: "Índice de figuras", target: figure.where(kind: image))
#pagebreak()
#outline(title: "Índice de tablas", target: figure.where(kind: table))

#pagebreak()

// ============ 1. RESUMEN EJECUTIVO ============
= Resumen Ejecutivo

Este informe corresponde al OBJETIVO 4 del Programa de Seguimiento Ambiental de los Ecosistemas con Acuicultura del IFOP (Instituto de Fomento Pesquero), desarrollado por el Departamento de Medio Ambiente, División de Investigación en Acuicultura, Puerto Montt. El objetivo evalúa la variabilidad ambiental y la exposición de áreas de emplazamiento acuícola a forzantes naturales y asociados al cambio climático, entre 2019 y 2025.

El análisis se apoya en dos escalas de observación: el registro de fondo de cada cast (2.363 registros estación×fecha en 20 zonas y 258 estaciones) y el perfil completo CTD (Conductividad, Temperatura y Profundidad) procesado a 1 m (140.787 registros, profundidades 1–349 m). Los datos se reconstruyeron desde los archivos originales aplicando trimming, despiking y bin averaging de 1 m.

Los valores regionales del registro de fondo son:

- Temperatura: media 9,73 °C (mediana 9,87 °C, desvío estándar 1,50 °C) sobre 2.310 registros válidos.
- Oxígeno disuelto: media 7,83 mg/L (mediana 7,52 mg/L, desvío estándar 2,81 mg/L) sobre 2.189 registros válidos.
- Salinidad: media 32,16 PSU (mediana 32,56 PSU, desvío estándar 1,54 PSU) sobre 2.247 registros válidos.

La cobertura temporal no es uniforme: 11 zonas cubren 2019–2025, 9 zonas tienen solo 2024–2025 y Quellón cubre 2023–2025. Seis combinaciones zona×variable muestran tendencia significativa en el registro de fondo: calentamiento en Quellón, aumento de oxígeno en Puyuhuapi y Reloncaví, y cambios de salinidad en Aysén, Butachauques y Desertores. En los perfiles completos, 179 combinaciones zona×profundidad×variable presentan tendencia significativa de anomalías; las series anuales arrojan 178 tendencias significativas concentradas en 8 zonas.

El informe incorpora además un análisis de capacidad productiva autorizada de los centros salmoneros, a partir de los informes IFOP de densidades de siembra (DS) y porcentaje de reducción de siembra (PRS). Entre noviembre de 2025 y mayo de 2026, los centros con informe DS reportaron 181.696.396 y 241.191.566 peces autorizados a sembrar, equivalentes a 693.889,4 t y 892.382,8 t de biomasa por ciclo, respectivamente. En esos dos períodos la cobertura es del 20,1 % de los 1.052 centros expuestos, pero la serie histórica 2016-2024 alcanza 1.147 centros, el 88,8 % de la tabla maestra de 1.292. La respuesta de la Subsecretaría a la solicitud de transparencia AH002T0007920 fija el marco: para salmónidos el máximo autorizado se establece por densidad de cultivo, de modo que el DS es la medida oficial de capacidad y el tonelaje por RCA solo aplica a centros con proyecto técnico aprobado.

La producción real se contrastó mediante informes de fiscalización de la SMA (SNIFA): 9 centros con datos completos (40.538,11 t reales sobre 49.771,00 t autorizadas, uso 81,4 %) y 30 centros con datos por ciclo (33 ciclos, 119.695,8 t reales sobre 170.951,0 t de límite acumulado, uso 70,0 %). En los 30 informes auditados no hay ningún ciclo con superación; la única superación numérica documentada en la tabla de 9 centros corresponde a CES LEUCAYEC (+727,7 t, +14,55 %), en proceso sancionatorio. El catastro de SNIFA cubre 1.171 de 1.292 centros (90,6 %).

#pagebreak()

// ============ 2. INTRODUCCIÓN ============
= Introducción

El objetivo 4 del seguimiento IFOP evalúa la variabilidad ambiental y la exposición de áreas de emplazamiento acuícola a forzantes naturales y asociados al cambio climático. El análisis pasa de una mera caracterización de condiciones oceanográficas a definir:

1. Un estado ambiental de referencia por zona y profundidad, basado en estadísticas descriptivas de temperatura, oxígeno y salinidad en el registro de fondo y en perfiles completos.
2. Trayectorias de cambio ambiental regional, estimadas como tendencias lineales anuales por zona y profundidad, con corrección por ciclo estacional.

Las zonas de referencia son las definidas en la base de macrofauna del IFOP (zona_mf), que agrupan estaciones por similitud ambiental y geográfica.

#pagebreak()

// ============ 3. MATERIALES Y MÉTODOS ============
= Materiales y Métodos

== 3.1. Fuentes de datos

- Compilacion_BD_CTD_SEGUIMIENTO_2019-2025.xlsx: CTD seguimiento 2019–2025 (archivo A, 45.820 filas, estaciones 1–32, sensor CTD SeaBird SBE19plus).
- datos CTD - marea roja.xlsx: CTD marea roja 2023–2025 (archivo B, 358.360 filas, 227 códigos únicos).
- estaciones_CTD_con_ZONA_MACROFAUNA.csv: 259 estaciones con zona de macrofauna asignada.
- gebco_profundidades_marea_roja.csv: batimetría GEBCO 2026 para 227 estaciones de marea roja.
- Catastro de unidades fiscalizables de SNIFA (SMA): 22.638 unidades; el RNA de cada centro se embebe en el nombre de la unidad, lo que permite mapear 1.171 de 1.292 centros (90,6 %) a su ficha de fiscalización.
- Listado oficial de concesiones de acuicultura SUBPESCA (noviembre 2026): 3.141 concesiones, 1.321 de salmón o trucha; cruzado con la tabla de centros (1.283 de 1.292).
- Respuesta de la Subsecretaría de Pesca y Acuicultura a la solicitud de transparencia AH002T0007920 (DJ 01596/2026): marco normativo de la capacidad autorizada y fuentes públicas disponibles.
- Informes históricos DS/PRS 2014-2024 (carpeta `densidades de siembra`): 237 informes con tabla por centro, extraídos para 14 períodos (2016-03 a 2024-11).

== 3.2. Procedimiento de procesamiento CTD (estándar oceánico)

Se aplicó el procedimiento estándar para perfiles CTD, basado en el paquete R oce, el informe de procesamiento DY026 del National Oceanography Centre y el protocolo para CTD montados en redes de arrastre de NOAA AFSC:

1. Lectura de archivos originales: los archivos .xlsx se leen como solo lectura, nunca se sobrescriben.
2. Trimming: se descartan datos de superficie y calibración. En el archivo A se excluyen las filas con FLAG_BOOL igual a 0; en el archivo B, las profundidades menores a 0,5 m.
3. Despiking: se eliminan valores atípicos por grupo estación×fecha con la regla del IQR (3×IQR).
4. Bin averaging: los datos se promedian en bins de 1 metro centrados en valores enteros (0,5–1,5 m para el bin 1 m), obteniendo un valor por variable por metro.
5. Perfiles procesados: se conserva cada nivel de profundidad bineado, con un registro por estación×fecha×profundidad.
6. Profundidad de fondo: en el archivo A se toma de la columna PROF_SECT_m; en el archivo B, de la batimetría GEBCO 2026 en la coordenada de la estación.
7. Unión con zonas: cada registro se asigna a su zona de macrofauna (zona_mf).

== 3.3. Zonificación: polígonos de zona de macrofauna

Las 20 zonas de macrofauna (zona_mf) se usan como referencia espacial para todo el análisis. Sus polígonos se construyeron a partir de las 259 estaciones de muestreo con el siguiente procedimiento:

1. Tesselación de Voronoi por estación, con shapely.voronoi_polygons sobre el bounding box de todas las estaciones. La tesselación se hace en grados; las regiones se recortan después.
2. Área marina = bounding box amplio alrededor de todas las estaciones menos la tierra combinada (intersección de Natural Earth 10 m y GSHHG alta resolución). Un punto es tierra solo si ambos datasets lo clasifican como tierra; esto permite que los fiordos y canales se consideren agua.
3. Asignación: cada región de Voronoi se asigna a la zona de su punto generador (estación) mediante contains/covers, y se recorta al área marina.
4. Dissolve por zona: las regiones se unen por zona_mf y se recortan de nuevo contra tierra. set_precision(1e-9) elimina astillas de borde.
5. Recorte a 100 km: cada zona se recorta a la unión de buffers geodésicos de 100 km alrededor de sus propias estaciones, generados con pyproj.Geod.
6. Topología por componentes conexas: después de restar tierra, se conservan solo las partes que están en la misma componente marina que una parte ancla.

Resultado: 20 polígonos de zona, sin solapamientos significativos y sin partes al otro lado de una barrera terrestre sin respaldo. Área total 190.724 km².

== 3.4. Estado de referencia

Por zona de macrofauna y profundidad se calculan número de registros, número de estaciones, rango de años y, para cada variable, media, mediana, percentiles 5/25/75/95 y desvío estándar. También se calcula la saturación del oxígeno (%sat) con la ecuación de Weiss (1970).

== 3.5. Trayectorias de cambio (series de tiempo por profundidad)

Por zona×profundidad×variable se calcula el promedio anual y se aplica:

a) Ciclo estacional anual: ajuste de mínimos cuadrados de la forma A = A_avg + A_amp·sin(2π·t/12) + A_pha·cos(2π·t/12), donde t es el mes (1–12).
b) Anomalías: se resta el ciclo estacional esperado de cada valor observado.
c) Tendencia lineal de anomalías: ajuste OLS de las anomalías contra el año, reportando pendiente, R², p-valor y error estándar. Se requieren al menos 3 años para calcular la tendencia.

Este enfoque de anomalías con ciclo estacional removido se contrasta con un segundo ajuste, OLS directamente sobre el promedio anual por zona×profundidad×variable; de ahí provienen las 178 tendencias presentadas en la sección de Resultados.

== 3.6. Limitaciones metodológicas

- Nueve zonas tienen datos solo para 2024–2025, de modo que no admiten tendencia.
- Varias tendencias se estiman con 3 años. Un R² cercano a 1 en esas condiciones refleja el escaso número de puntos, no una relación excepcionalmente fuerte.
- Las profundidades de fondo derivadas de GEBCO_2026 tienen resolución de 15 segundos de arco (unos 450 m) y no representan la batimetría local de fiordos y canales.
- El archivo B (marea roja) reporta oxígeno en ml/L; se convierte a mg/L con el factor estándar 1,429 mg/ml.
- 43.474 registros del archivo B carecen de profundidad de fondo.
- SNIFA impone una cuota de descargas por IP; la extracción de PDFs de fiscalización quedó interrumpida y es reanudable (reintentos programados para el 21 de diciembre de 2026).
- Una parte de los informes DS históricos está escaneada y sin texto extraíble, y quedó excluida de la extracción; los períodos 2014-2015 y 2019 tienen cobertura parcial o nula.
- 9 centros de la tabla maestra no aparecen en el listado oficial de concesiones SUBPESCA (noviembre 2026).

#pagebreak()

// ============ 4. RESULTADOS ============
= Resultados

== 4.1. Estado de referencia regional

El cuadro 1 presenta las estadísticas regionales agregadas para todas las zonas y profundidades combinadas, calculadas sobre el registro de fondo.

#cuadro(
  table(
    columns: (3.2cm, 2.4cm, 2.4cm, 2.6cm),
    align: center,
    [Variable], [Media], [Mediana], [Desvío estándar],
    [Temperatura (°C)], [9,73], [9,87], [1,50],
    [Oxígeno (mg/L)], [7,83], [7,52], [2,81],
    [Salinidad (PSU)], [32,16], [32,56], [1,54],
  ),
  caption: [Estadísticas regionales del estado de referencia (2019–2025). n temperatura = 2.310, n oxígeno = 2.189, n salinidad = 2.247 registros válidos (registro de fondo).],
)

== 4.2. Resumen regional por profundidad

El cuadro 2 resume las condiciones por nivel de profundidad, promediando todas las zonas y años disponibles.

#cuadro(
  table(
    columns: (2.2cm, 1.8cm, 2.2cm, 2.2cm, 2.2cm, 1.6cm),
    align: center,
    [Prof. (m)], [n reg.], [Temp. media (°C)], [O2 media (mg/L)], [Sal. media (PSU)], [n zonas],
    [1], [2.127], [10,26], [10,04], [29,42], [20],
    [10], [2.295], [10,01], [9,53], [30,66], [20],
    [20], [2.176], [9,80], [8,83], [31,29], [19],
    [30], [1.935], [9,69], [8,53], [31,58], [19],
    [50], [1.337], [9,81], [7,54], [31,98], [17],
    [100], [253], [9,88], [6,28], [31,75], [12],
    [200], [126], [10,21], [5,05], [32,71], [9],
    [300], [22], [10,30], [4,67], [32,99], [6],
  ),
  caption: [Resumen regional por profundidad (2019–2025). n reg. = número de registros de perfil; n zonas = número de zonas con datos en esa profundidad.],
)

La salinidad superficial (29,42 PSU a 1 m) es consistente con la descarga de agua dulce de fiordos y canales; por debajo de 50 m se estabiliza en torno a 32 PSU. El oxígeno desciende de 10,03 mg/L en superficie a 4,67 mg/L a 300 m. Ese gradiente es coherente con una columna estratificada y con consumo de oxígeno en profundidad.

== 4.3. Tendencias del registro de fondo

El cuadro 3 lista las seis combinaciones zona×variable con tendencia significativa (p menor que 0,05) en el registro de fondo. La tendencia se ajusta sobre el promedio anual de la zona contra el año calendario.

#cuadro(
  table(
    columns: (2.2cm, 2.8cm, 2.6cm, 1.6cm, 1.4cm, 1.5cm),
    align: center,
    [Zona], [Variable], [Tendencia anual], [p-valor], [R²], [n años],
    [Reloncaví], [Oxígeno (mg/L)], [+0,64], [0,026], [0,66], [7],
    [Butachauques], [Salinidad (PSU)], [−0,05], [0,031], [0,73], [6],
    [Desertores], [Salinidad (PSU)], [−0,08], [0,029], [0,65], [7],
    [Quellón], [Temperatura (°C)], [+0,88], [0,023], [1,00], [3],
    [Puyuhuapi], [Oxígeno (mg/L)], [+0,37], [0,022], [0,77], [6],
    [Aysén], [Salinidad (PSU)], [+0,41], [0,0496], [0,66], [6],
  ),
  caption: [Tendencias significativas del registro de fondo (2019–2025). n años = años con promedio anual válido en la zona.],
)

#figura(
  image("figuras/series_tendencias_fondo.png", width: 90%),
  caption: [Series anuales del registro de fondo y de 10 m en las seis zonas con tendencia significativa. La línea discontinua de color es el ajuste OLS sobre el año real; la gris solo une los valores de 10 m, sin ajuste, y en Aysén su pendiente (+0,64/año) no es significativa (p=0,092). Fondo y 10 m no siempre se mueven juntos: en Aysén ambas profundidades se salinizan, pero el fondo lo hace con menor pendiente y menos dispersión; en Butachauques ambas se desalinizan y la señal de 10 m es más errática.],
)

== 4.4. Tendencias por profundidad (anomalías con ciclo estacional removido)

Con el perfil completo se detectaron 179 combinaciones zona×profundidad×variable con tendencia significativa de anomalías: 41 en temperatura, 48 en oxígeno y 90 en salinidad. El cuadro 4 muestra bloques seleccionados, no un ranking: procesos continuos en profundidad aparecen como varias filas contiguas.

#cuadro(
  table(
    columns: (2.4cm, 1.2cm, 3.0cm, 2.2cm, 1.4cm, 1.1cm, 1.2cm),
    align: center,
    [Zona], [Prof. (m)], [Variable], [Tendencia anual], [p-valor], [R²], [n años],
    [Butachauques], [285], [Salinidad (PSU)], [−0,04], [0,047], [0,99], [3],
    [Butachauques], [295], [Salinidad (PSU)], [−0,04], [0,001], [1,00], [3],
    [Butachauques], [304], [Salinidad (PSU)], [−0,04], [0,045], [1,00], [3],
    [Quellón], [3], [Temperatura (°C)], [+1,07], [0,043], [0,996], [3],
    [Quellón], [10], [Temperatura (°C)], [+0,99], [0,024], [0,999], [3],
    [Quellón], [22], [Temperatura (°C)], [+0,87], [0,005], [1,00], [3],
    [Aysén], [44], [Salinidad (PSU)], [+0,60], [0,030], [0,73], [6],
    [Aysén], [56], [Salinidad (PSU)], [+0,49], [0,047], [0,67], [6],
    [Aysén], [239], [Salinidad (PSU)], [−0,14], [0,013], [0,82], [6],
    [Aysén], [247], [Salinidad (PSU)], [−0,14], [0,015], [0,81], [6],
    [Aysén], [248], [Salinidad (PSU)], [−0,08], [0,037], [0,70], [6],
    [Aysén], [251], [Salinidad (PSU)], [−0,08], [0,037], [0,70], [6],
  ),
  caption: [Bloques seleccionados de tendencias significativas de anomalías (p menor que 0,05). Los bloques continuos en profundidad corresponden a un mismo proceso, no a observaciones independientes.],
)

== 4.5. Series de tiempo por variable (OLS sobre promedio anual)

Como control independiente del método de anomalías, se ajustó OLS directamente sobre el promedio anual por zona×profundidad×variable. Se detectaron 178 tendencias significativas en 8 zonas y 106 profundidades.

#cuadro(
  table(
    columns: (2.2cm, 1.8cm, 2.2cm, 2.2cm, 1.8cm, 1.6cm),
    align: center,
    [Variable], [n tend. sig.], [Pendiente media], [Cambio por década], [R² medio], [p-valor mínimo],
    [Temperatura (°C)], [41], [+0,57 °C/año], [+5,71 °C/década], [0,99], [0,006],
    [Oxígeno (mg/L)], [46], [+0,32 mg/L/año], [+3,24 mg/L/década], [0,88], [0,003],
    [Salinidad (PSU)], [91], [+0,09 PSU/año], [+0,95 PSU/década], [0,78], [0,001],
  ),
  caption: [Resumen de tendencias significativas por variable (series de tiempo anual, 2019–2025).],
)

Que 178 tendencias se repartan en solo 8 zonas no es un defecto del método: las series anuales solo son estimables donde hay al menos tres años por zona×profundidad, y eso ocurre en 11 zonas. Las 8 nombradas (Aysén, Butachauques, Puyuhuapi, Desertores, Quellón, Estuario, Reloncaví y Moraleda) superan el umbral de significancia; Ayacara, Chaulinec y Chaitén son estimables pero no alcanzan el umbral de p = 0,05.

== 4.6. Tendencias de temperatura

El calentamiento se concentra en Quellón, entre 3 y 23 m, con aumentos de hasta +1,07 °C/año.

#cuadro(
  table(
    columns: (2.4cm, 1.8cm, 2.2cm, 2.2cm, 1.8cm, 1.6cm),
    align: center,
    [Zona], [Prof. (m)], [Pendiente (°C/año)], [Cambio por década], [p-valor], [R²],
    [Quellón], [3], [+1,07], [+10,73], [0,043], [0,996],
    [Quellón], [4], [+1,06], [+10,61], [0,039], [0,996],
    [Quellón], [5], [+1,03], [+10,34], [0,035], [0,997],
    [Quellón], [6], [+1,02], [+10,19], [0,037], [0,997],
    [Quellón], [7], [+1,01], [+10,09], [0,036], [0,997],
  ),
  caption: [Tendencias de calentamiento significativas en temperatura (top 5 por pendiente).],
)

== 4.7. Tendencias de oxígeno disuelto

El oxígeno presenta 46 tendencias significativas, con los aumentos más fuertes en Butachauques entre 2 y 7 m.

#cuadro(
  table(
    columns: (2.4cm, 1.8cm, 2.2cm, 2.2cm, 1.8cm, 1.6cm),
    align: center,
    [Zona], [Prof. (m)], [Pendiente (mg/L/año)], [Cambio por década], [p-valor], [R²],
    [Butachauques], [6], [+0,97], [+9,78], [0,017], [0,966],
    [Butachauques], [5], [+0,97], [+9,77], [0,018], [0,965],
    [Butachauques], [4], [+0,97], [+9,70], [0,017], [0,967],
    [Butachauques], [7], [+0,97], [+9,67], [0,018], [0,965],
    [Butachauques], [2], [+0,96], [+9,63], [0,014], [0,972],
  ),
  caption: [Tendencias de oxígeno disuelto significativas (top 5 por pendiente).],
)

== 4.8. Tendencias de salinidad

La salinidad reúne el mayor número de tendencias significativas (91), con los cambios más fuertes en Reloncaví (desalinización somera) y Aysén (salinización somera).

#cuadro(
  table(
    columns: (2.4cm, 1.8cm, 2.2cm, 2.2cm, 1.8cm, 1.6cm),
    align: center,
    [Zona], [Prof. (m)], [Pendiente (PSU/año)], [Cambio por década], [p-valor], [R²],
    [Reloncaví], [3], [−0,92], [−9,18], [0,033], [0,997],
    [Reloncaví], [4], [−0,75], [−7,50], [0,007], [1,000],
    [Reloncaví], [5], [−0,62], [−6,15], [0,036], [0,997],
    [Aysén], [44], [+0,60], [+6,02], [0,030], [0,732],
    [Aysén], [31], [+0,59], [+5,92], [0,047], [0,668],
  ),
  caption: [Tendencias de salinidad significativas (top 5 por magnitud de la pendiente).],
)

== 4.9. Análisis por estación

El análisis por zona agrega señal y puede ocultar la heterogeneidad dentro de cada zona. Repetir el mismo procedimiento estación por estación muestra cuántas estaciones individualmente sostienen una tendencia.

#cuadro(
  table(
    columns: (2.8cm, 1.8cm, 2.0cm, 2.2cm, 2.4cm),
    align: center,
    [Variable], [Profundidad], [Estaciones], [Con 3+ años], [Con tendencia sig.],
    [Temperatura (°C)], [10 m], [258], [44], [6],
    [Temperatura (°C)], [Fondo], [258], [45], [3],
    [Oxígeno (mg/L)], [10 m], [258], [45], [1],
    [Oxígeno (mg/L)], [Fondo], [258], [45], [0],
    [Salinidad (PSU)], [10 m], [258], [35], [2],
    [Salinidad (PSU)], [Fondo], [258], [45], [1],
  ),
  caption: [Resumen del análisis por estación (2019–2025). Con 3+ años = estaciones con al menos 3 años de datos anuales. Con tendencia sig. = p menor que 0,05.],
)

#cuadro(
  table(
    columns: (2.2cm, 1.8cm, 2.4cm, 1.6cm, 1.2cm, 1.8cm, 1.4cm, 1.2cm),
    align: center,
    [Zona], [Estación], [Variable], [Prof.], [n años], [Pendiente/año], [p-valor], [R²],
    [Chaulinec], [10], [Temperatura (°C)], [10 m], [7], [−0,11], [0,0480], [0,576],
    [Desertores], [11], [Salinidad (PSU)], [Fondo], [7], [−0,05], [0,0299], [0,644],
    [Quellón], [L22N1], [Oxígeno (mg/L)], [10 m], [3], [−0,51], [0,0109], [1,000],
    [Quellón], [L22N2], [Temperatura (°C)], [10 m], [3], [+1,20], [0,0434], [0,995],
    [Quellón], [L16N1], [Temperatura (°C)], [10 m], [3], [+1,12], [0,0278], [0,998],
    [Quellón], [L22N3], [Temperatura (°C)], [10 m], [3], [+1,10], [0,0042], [1,000],
    [Quellón], [L24N1], [Temperatura (°C)], [10 m], [3], [+0,98], [0,0168], [0,999],
    [Quellón], [L16N1], [Temperatura (°C)], [Fondo], [3], [+1,03], [0,0179], [0,999],
    [Quellón], [L24N1], [Temperatura (°C)], [Fondo], [3], [+0,89], [0,0177], [0,999],
    [Chaitén], [13], [Salinidad (PSU)], [10 m], [6], [−0,09], [0,0290], [0,735],
    [Aysén], [21], [Salinidad (PSU)], [10 m], [3], [+0,09], [0,0367], [0,997],
    [Aysén], [32], [Temperatura (°C)], [10 m], [3], [−0,61], [0,0182], [0,999],
    [Aysén], [24], [Temperatura (°C)], [Fondo], [6], [−0,12], [0,0245], [0,756],
  ),
  caption: [Estaciones con tendencia significativa (p menor que 0,05) en el análisis por estación (2019–2025). Pendiente en la unidad de la variable por año.],
)

#figura(
  image("figuras/series_estaciones_temperatura_fondo.png", width: 90%),
  caption: [Series anuales de temperatura por estación con tendencia significativa, registro de fondo. Una línea por estación, coloreada por zona.],
)

#figura(
  image("figuras/series_estaciones_temperatura_10m.png", width: 90%),
  caption: [Series anuales de temperatura por estación con tendencia significativa, a 10 m.],
)

#figura(
  image("figuras/series_estaciones_oxigeno_10m.png", width: 90%),
  caption: [Series anuales de oxígeno por estación con tendencia significativa, a 10 m. No hay estaciones con tendencia significativa en el registro de fondo.],
)

#figura(
  image("figuras/series_estaciones_salinidad_fondo.png", width: 90%),
  caption: [Series anuales de salinidad por estación con tendencia significativa, registro de fondo.],
)

#figura(
  image("figuras/series_estaciones_salinidad_10m.png", width: 90%),
  caption: [Series anuales de salinidad por estación con tendencia significativa, a 10 m.],
)

#pagebreak()

// ============ 5. DISCUSIÓN ============
= Discusión

== 5.1. Capacidad productiva autorizada y exposición

El objetivo 4 del seguimiento IFOP evalúa la exposición de las áreas de emplazamiento acuícola a forzantes naturales y asociados al cambio climático. Para completar ese diagnóstico, el informe incorpora la capacidad productiva autorizada de los centros salmoneros, extraída de los informes IFOP de densidades de siembra (DS) y porcentaje de reducción de siembra (PRS). Los DS reportan el número de peces autorizados a sembrar por centro y el peso de cosecha esperado; los PRS establecen una propuesta de reducción o crecimiento de siembra por titular y un límite de peces por ACS. Cruzamos ambos instrumentos con la tabla de 1.292 centros salmoneros únicos (1.297 filas, 5 duplicados idénticos) y con la exposición ambiental de las 20 zonas de macrofauna, definida a partir de los datos CTD 2019–2025.

=== Marco normativo y fuentes oficiales

La Subsecretaría de Pesca y Acuicultura, en respuesta a la solicitud de transparencia AH002T0007920 (DJ 01596/2026), rechazó entregar un consolidado de máxima producción por centro por volumen (cerca de 1.300 centros con 3 a 5 resoluciones cada uno, artículo 21 N°1 de la ley 20.285) y remitió a tres fuentes públicas: el catastro de SNIFA, el Registro de Concesiones de Acuicultura y las resoluciones sanitarias. La respuesta fija un punto normativo clave: para salmónidos el máximo de operación lo establece la Subsecretaría vía densidad de cultivo (número máximo de ejemplares por jaula por periodo productivo), de modo que los informes de densidad de siembra (DS) son la medida oficial de capacidad, y el tonelaje por Resolución de Calificación Ambiental solo aplica a los centros con proyecto técnico aprobado.

El listado oficial de concesiones de acuicultura (noviembre 2026) contiene 3.141 concesiones, de las cuales 1.321 corresponden a salmón o trucha. Cruzado con la tabla maestra de 1.292 centros, 1.283 (99,3 %) aparecen en el listado; 9 no (101769, 102192, 102493, 103306, 103307, 110138, 110314, 110574, 110583). El catastro de unidades fiscalizables de SNIFA, por su parte, permite vincular 1.171 de 1.292 centros (90,6 %) con su ficha de fiscalización mediante el RNA.

=== Serie histórica de capacidad autorizada (2016-2024)

Los informes DS históricos (2014-2024) se procesaron por clasificación de contenido y extracción de la tabla por centro: 2.852 registros de centro por período, 1.147 centros únicos y 14 períodos, de marzo de 2016 a noviembre de 2024. La serie cubre el 88,8 % de la tabla maestra, de modo que la baja cobertura de los cortes 2025-2026 (20,1 %) refleja el período reciente y no la historia del instrumento. La extracción es reproducible (script `extraer_ds_historicos.py`) y el archivo de integración para el cruce maestro es `ds_antiguos_integrar.csv`.

=== Capacidad autorizada por zona

Los informes DS cubren dos periodos: noviembre de 2025 y mayo de 2026. En mayo de 2026, 279 centros en 13 zonas reportaron 241.191.566 peces autorizados a sembrar, equivalentes a 892.382,8 t de biomasa por ciclo de siembra. La conversión usa el peso de cosecha declarado en cada informe: 4,5 kg para salmón del Atlántico y 2,9 kg para salmón coho y trucha arcoíris; biomasa (t) = peces × peso (kg) / 1000.

La tabla 1 cruza la capacidad autorizada con la exposición ambiental (número de centros de salmonicultura y tendencias de anomalía significativas en el análisis CTD). Solo 13 de las 20 zonas exposicionadas tienen informe DS en mayo de 2026. Las siete restantes: Chaitén, Desertores, Ancud, Chacao, Calbuco, Reloncaví y Estuario. Cuentan con centros expuestos pero sin capacidad DS reportada.

#cuadro(
  table(
    columns: (2.2cm, 1.4cm, 1.6cm, 1.6cm, 1.8cm, 1.8cm, 1.4cm, 1.6cm),
    align: center,
    [Zona], [Centros DS], [Centros expuestos], [Peces autorizados], [Biomasa ciclo (t)], [Tend. anomalía sig.], [Ratio exp./DS], [Centros sin DS %],
    [Pta. Arenas], [1], [53], [945.000], [4.252,5], [0], [53,00], [98,11 %],
    [Natales], [12], [38], [14.110.200], [63.496,0], [0], [3,17], [68,42 %],
    [Aysén], [25], [187], [19.386.000], [71.285,0], [40], [7,48], [86,63 %],
    [Puyuhuapi], [30], [40], [24.948.400], [96.738,2], [44], [1,33], [25,00 %],
    [Moraleda], [61], [196], [44.346.805], [149.582,1], [6], [3,21], [68,88 %],
    [Guaitecas], [19], [146], [15.272.530], [65.846,4], [0], [7,68], [86,99 %],
    [Quellón], [2], [56], [3.550.656], [14.536,9], [21], [28,00], [96,43 %],
    [Chiloé central], [32], [44], [38.284.662], [141.793,1], [0], [1,38], [27,27 %],
    [Chaulinec], [3], [20], [3.845.000], [15.790,5], [0], [6,67], [85,00 %],
    [Ayacara], [3], [21], [2.702.150], [9.010,3], [0], [7,00], [85,71 %],
    [Tenaun], [3], [28], [3.500.000], [10.150,0], [0], [9,33], [89,29 %],
    [Butachauques], [7], [53], [7.218.807], [28.004,6], [52], [7,57], [86,79 %],
    [Hornopirén], [13], [36], [14.383.174], [53.971,8], [0], [2,77], [63,89 %],
  ),
  caption: [Capacidad autorizada (DS, mayo 2026) y exposición ambiental por zona de macrofauna. Centros expuestos = centros de salmonicultura en la zona según la tabla de centros. Tend. anomalía sig. = tendencias significativas de anomalías en series de profundidad (p < 0,05). Ratio exp./DS = centros expuestos dividido por centros con informe DS. Centros sin DS % = porcentaje de centros expuestos sin informe DS.],
)

Cinco zonas concentran el 70 % de la biomasa autorizada por ciclo en mayo de 2026: Sin zona (centros sin zona_mf asignada, 167.925,4 t), Moraleda (149.582,1 t), Chiloé central (141.793,1 t), Puyuhuapi (96.738,2 t) y Aysén (71.285,0 t). Aysén es la zona que combina mayor exposición (187 centros, 19 ACS) con el mayor número de tendencias de anomalía significativas (40), seguido de Puyuhuapi (40 centros, 4 tendencias de fondo y 44 de anomalía) y Moraleda (196 centros, 17 ACS, 6 tendencias de anomalía).

Por el contrario, Pta. Arenas, Quellón y Butachauques muestran baja capacidad DS reportada frente a alta exposición: 53, 56 y 53 centros expuestos respectivamente, pero solo 1, 2 y 7 centros con informe DS. Su ratio de centros expuestos por centro con DS supera 25 en Quellón, lo que indica que la mayoría de sus centros no tiene capacidad declarada en los informes DS.

=== Sobre-capacidad por ACS

Cruzamos los peces autorizados por DS con los límites de peces por ACS del PRS. En mayo de 2026, 22 ACS tienen información DS y 26 tienen límite PRS. El ratio global DS/PRS es 0,73: los peces autorizados por DS suman 241,2 millones, mientras que los límites PRS suman 330,9 millones.

Solo un ACS presenta sobre-capacidad potencial, es decir, peces autorizados por DS superiores al límite PRS: 17A Hornopirén (DS 22.687.103 peces frente a límite PRS 21.326.550; exceso de 1.360.553 peces, ratio 1,06). En los restantes 21 ACS con ambos valores, el límite PRS es igual o superior a los peces autorizados por DS. Tres ACS (29, 51A, 51B, 51C) aparecen solo en PRS sin reporte DS, y el ACS 51 tiene DS pero sin límite PRS.

=== Concentración por titular

En mayo de 2026, 38 titulares operan centros con informe DS. Los tres mayores por biomasa autorizada por ciclo son MOWI CHILE S.A. (107.493,1 t, 23 centros), EXPORTADORA LOS FIORDOS LTDA. (101.498,3 t, 50 centros) y EMPRESAS AQUACHILE S.A. (83.753,0 t, 41 centros). Juntos concentran el 32,80 % de la biomasa total autorizada; los cinco primeros alcanzan el 44,54 %.

=== Cambio entre periodos (noviembre 2025 a mayo 2026)

Comparando las zonas presentes en ambos periodos, Moraleda aumentó sus peces autorizados un 98,12 % (de 22.383.740 a 44.346.805) y Natales un 74,20 % (de 8.100.000 a 14.110.200). En el extremo opuesto, Pta. Arenas cayó un 94,85 % (de 18.351.000 a 945.000) y Quellón un 80,49 % (de 18.196.305 a 3.550.656). El total de peces máximos a sembrar del PRS creció un 18,14 % entre noviembre de 2025 y mayo de 2026 (de 128.836.596 a 152.207.542) y un 51,8 % hasta octubre de 2026 (195.651.585).

=== Capacidad reportada frente a capacidad real

Los informes DS cubren solo 211 de los 1.052 centros de salmonicultura expuestos en las 20 zonas (20,1 %) en los cortes 2025-2026. Los 789 centros restantes no tienen peces ni biomasa declarada en esos informes, por lo que la capacidad real total no es calculable a partir de esos cortes. La serie histórica 2016-2024 cambia la escala del problema: cubre 1.147 de 1.292 centros (88,8 %), de modo que la brecha es propia del período reciente y no del instrumento. Aun así, cualquier extrapolación de la capacidad real a los centros sin informe sería una suposición no respaldada por los datos y no se reporta como resultado.

=== Producción real vs capacidad autorizada (SNIFA)

El Sistema Nacional de Información de Fiscalización Ambiental (SNIFA) de la Superintendencia del Medio Ambiente (SMA) publica informes técnicos de fiscalización que contrastan la producción máxima autorizada por Resolución de Calificación Ambiental (RCA) con la producción real declarada (cosecha recibida por planta de proceso más mortalidad, según el art. 2 letra n del D.S. 320/2001). Se revisaron 9 centros con informes de fiscalización disponibles y se documentaron 3 casos adicionales de sanción por sobreproducción.

#cuadro(
  table(
    columns: (2.6cm, 2.6cm, 2.2cm, 2.2cm, 2.0cm, 1.6cm, 1.6cm),
    align: center,
    [Centro], [Titular], [Autorizada (t)], [Real (t)], [Superación (t)], [Uso %], [Período],
    [CES BETECOI], [EMPRESAS AQUACHILE S.A.], [7.344], [4.719,91], [0,00], [64,3 %], [04/03/2024 - 20/10/2024],
    [CES CENTRO DETICO], [GRANJA MARINA TORNAGALEONES S.A.], [4.400], [3.633,06], [0,00], [82,6 %], [25/03/2024 - 12/01/2025],
    [CES TANGBAC], [SALMONES BLUMAR S.A.], [5.400], [4.634,76], [0,00], [85,8 %], [17/07/2023 - 15/09/2024],
    [CES ESTER], [INVERMAR S.A.], [6.000], [3.779,60], [0,00], [63,0 %], [05/08/2019 - 22/03/2021],
    [CES PUNTA GODDARD], [AUSTRALIS MAR S.A.], [5.967], [5.353,25], [0,00], [89,7 %], [17/10/2022 - 10/03/2024],
    [CES TELELE], [PRODUCTOS DEL MAR VENTISQUEROS S.A.], [4.500], [4.109,29], [0,00], [91,3 %], [29/07/2024 - 27/07/2025],
    [CES CANAL TEMUAN], [EMPRESAS AQUACHILE S.A.], [5.760], [3.991,10], [0,00], [69,3 %], [08/04/2024 - 18/05/2025],
    [CES DRING 3], [SALMONES BLUMAR S.A.], [5.400], [4.589,44], [0,00], [85,0 %], [12/02/2024 - 11/05/2025],
    [CES LEUCAYEC], [RNA 110860], [5.000], [5.727,70], [727,70], [114,6 %], [13/03/2019 - 04/07/2020],
  ),
  caption: [Producción real vs capacidad autorizada por centro de cultivo (fuente: informes técnicos de fiscalización ambiental de SNIFA/SMA). Producción real = cosecha recibida por planta de proceso + mortalidad declarada en SIFA. Uso % = producción real dividido por producción autorizada.],
)

De los 9 centros con datos completos, 8 operaron dentro de su capacidad autorizada (uso entre 63,0 % y 91,3 %) y 1 centro (CES LEUCAYEC, RNA 110860) superó su límite autorizado en 727,7 toneladas de biomasa (+14,55 % sobre las 5.000 t autorizadas por RCA 371/2008), durante el ciclo productivo 13/03/2019 al 04/07/2020. El uso medio de la capacidad autorizada en los centros evaluados fue del 81,4 %.

Además, la SMA documentó procesos sancionatorios por sobreproducción en al menos 2 centros adicionales sin cifras numéricas públicas en los informes revisados: CES PUNTA LOBOS (RNA 120164, titular AUSTRALIS MAR S.A., RCA 229/2012, ciclo nov 2017-ago 2019) y CES MORALEDA (titular AUSTRALIS MAR S.A., autodenuncia de 31 CES). Estos casos confirman que la sobreproducción no es un hecho aislado, aunque su frecuencia real no es cuantificable a partir de los datos públicos disponibles.

La producción real reportada por los 9 centros con datos completos suma 40.538,11 toneladas sobre una capacidad autorizada de 49.771,00 toneladas. Esta cobertura representa solo el 0,9 % de los 1.052 centros de salmonicultura expuestos en las 20 zonas de macrofauna, por lo que no es extrapolable al universo total.

La revisión de informes de fiscalización se amplió a 30 centros con datos por ciclo, extraídos de 33 informes (`integracion_smith_a_lead.csv`). En esos informes la superación es de 0,00 t en todos los ciclos: la producción acumulada suma 119.695,8 t frente a un límite acumulado de 170.951,0 t (uso del 70,0 %). Dos de estos centros coinciden con la tabla anterior (CES ESTER y CES DRING 3) y sus cifras concuerdan; los otros 28 son centros adicionales con dato por ciclo. La superación numérica documentada por la SMA (CES LEUCAYEC) proviene de un proceso sancionatorio y no está entre los 30 informes auditados aquí; los casos sancionatorios (PUNTA LOBOS, MORALEDA) provienen de documentos de sanción, no de informes de fiscalización de producción.

=== Relación entre capacidad autorizada y tendencias ambientales

Calculamos correlaciones de Pearson entre la biomasa autorizada por ciclo y el número de centros expuestos, y entre la biomasa y el número de tendencias de anomalía significativas, sobre las 13 zonas que tienen tanto DS como exposición en mayo de 2026. Ninguna correlación alcanza significación estadística (α = 0,05): biomasa vs centros expuestos r = 0,51 (p = 0,074); biomasa vs tendencias de anomalía r = 0,06 (p = 0,85); peces autorizados vs tendencias r = 0,05 (p = 0,86). Con n = 13, el test tiene baja potencia y los intervalos de confianza son amplios. No se declara relación estadística entre la capacidad autorizada y la magnitud del cambio ambiental detectado por CTD.

=== Zonas prioritarias de monitoreo

Combinando capacidad autorizada, exposición y tendencias CTD, cinco zonas destacan como prioritarias:

1. Puyuhuapi (prioridad máxima): oxígeno de referencia más bajo (4,67 mg/L), 44 tendencias de anomalía significativas, aumento de oxígeno de fondo (+0,37 ml/L/año, p = 0,0222) y 24,9 millones de peces autorizados (mayo 2026).
2. Aysén: 187 centros expuestos, 40 tendencias de anomalía significativas, salinización de fondo (+0,414 psu/año, p = 0,0496) y contraste vertical de salinidad (salinización sobre 56 m, desalinización bajo 239 m), con 19,4 millones de peces autorizados.
3. Moraleda: 196 centros expuestos (el mayor número), 17 ACS, 6 tendencias de anomalía significativas y 44,3 millones de peces autorizados, la biomasa más alta entre zonas con cruce de exposición.
4. Quellón: calentamiento de fondo (+0,882 °C/año, p = 0,0235, R² = 1,00) y de perfil (+1,01 a +1,07 °C/año, 3–23 m), 21 tendencias de anomalía significativas, pero solo 2 centros con informe DS (96 % sin DS).
5. Butachauques: 52 tendencias de anomalía significativas (el mayor conteo), aumento de oxígeno en perfil (+0,96 a +0,98 ml/L/año, 2–7 m) y 7,2 millones de peces autorizados, con 87 % de centros sin DS.

== 5.2. Limitaciones

El análisis de capacidad autorizada presenta varias limitaciones metodológicas:

- Cobertura parcial de DS: solo el 20,1 % de los centros expuestos tiene informe DS. Siete zonas de exposición no tienen capacidad DS reportada en absoluto.
- Peso cosecha constante: la biomasa por ciclo asume 4,5 kg (salmón Atlántico) o 2,9 kg (coho/trucha) sin considerar mortalidad, duración real de ciclo ni peso actual de los centros.
- DS como techo, no como cosecha: los peces autorizados a sembrar son un techo administrativo, no una medida de biomasa efectivamente cosechada.
- PRS como propuesta: el porcentaje de reducción de siembra es una propuesta administrativa, no un límite firme de producción.
- n pequeño para correlaciones: 13 zonas para los tests de correlación; los p-valores son indicativos, no concluyentes.
- 3 códigos DS sin match: 102281, 110938 y 110752 no se vinculan a la tabla de centros; su zona y titular son desconocidas.
- 1 duplicado contabilizado una vez: 110928 aparece en IT 271 y IT 272 (mayo 2026) con el mismo valor; se cuenta una vez en los agregados.

#pagebreak()

// ============ 6. CONCLUSIONES ============
= Conclusiones

1. El estado ambiental de referencia regional combina temperaturas frías (media 9,73 °C), oxígeno moderado (7,83 mg/L) y salinidad cercana a la del océano abierto (32,16 PSU). La heterogeneidad entre zonas y profundidades refleja la complejidad de fiordos y canales de la Patagonia chilena, no un régimen único.

2. El registro de fondo entrega seis tendencias significativas. Las de oxígeno en Puyuhuapi y Reloncaví y la de salinidad en Desertores son las mejor sustentadas por número de años.

3. Las señales más intensas (calentamiento de Quellón y desalinización profunda de Butachauques en el perfil) se apoyan en tres años. Deben tratarse como alertas tempranas, no como tasas consolidadas. La desalinización profunda de Aysén (239–251 m), con seis años y R² de 0,70–0,82, es la tendencia más defendible del análisis por profundidad; su salinidad de fondo, en cambio, sube +0,41 PSU/año y queda en el borde de la significancia.

4. Aysén muestra un contraste vertical que el registro de fondo oculta: salinización sobre los 56 m y desalinización bajo los 239 m. Analizar solo el fondo habría promediado procesos opuestos.

5. Nueve zonas cuentan con dos años de datos y no admiten evaluación de tendencia. Sostener su monitoreo es la condición para incorporarlas al diagnóstico de cambio.

6. Las zonas con menor oxígeno de referencia (Puyuhuapi, Moraleda, Chaitén, Estuario) son candidatas a monitoreo prioritario de oxígeno. Ninguna muestra tendencia negativa: las 46 tendencias significativas de oxígeno son positivas, y Puyuhuapi ya registra un aumento de fondo. Conviene verificar si se trata de una recuperación o de una oscilación de corto plazo.

7. La capacidad productiva autorizada (densidades de siembra) cubre el 20,1 % de los 1.052 centros expuestos en los cortes 2025-2026 (789 centros sin informe vigente), pero la serie histórica 2016-2024 cubre 1.147 de 1.292 centros (88,8 %). Según la respuesta de la Subsecretaría (AH002T0007920), el DS es la medida oficial de capacidad para salmónidos y el tonelaje por RCA solo aplica a centros con proyecto técnico aprobado. La cobertura es especialmente baja en los cortes recientes de Aysén (25 de 187 centros con DS), Guaitecas (19 de 146) y Moraleda (61 de 196), las zonas con mayor exposición y número de tendencias ambientales significativas.

8. Solo un ACS presenta sobre-capacidad potencial (peces autorizados por DS superiores al límite PRS): 17A Hornopirén, con un exceso de 1.360.553 peces. En los restantes 21 ACS con ambos valores, el límite PRS es igual o superior a los peces autorizados por DS.

9. La concentración de la capacidad autorizada es alta: los tres mayores titulares (MOWI, Exportadora Los Fiordos, Empresas Aquachile) concentran el 32,80 % de la biomasa autorizada por ciclo; los cinco primeros, el 44,54 %. No se detectó relación estadística entre la capacidad autorizada y el número de tendencias ambientales significativas (n = 13 zonas; todas las correlaciones con p > 0,05).

10. La producción real declarada por 9 centros fiscalizados por la SMA suma 40.538,11 toneladas sobre una capacidad autorizada de 49.771,00 toneladas (uso medio del 81,4 %). La ampliación a 30 centros con datos por ciclo (33 ciclos) muestra 0 superaciones y un uso del 70,0 % (119.695,8 t frente a 170.951,0 t de límite acumulado). Ocho de los 9 centros operaron dentro de su límite; solo CES LEUCAYEC (RNA 110860) superó su capacidad en 727,7 toneladas (+14,55 % sobre las 5.000 t autorizadas por RCA 371/2008, ciclo 2019-2020), en proceso sancionatorio. La SMA documentó adicionalmente procesos sancionatorios por sobreproducción en CES PUNTA LOBOS (RNA 120164) y CES MORALEDA (autodenuncia de 31 centros). El catastro de SNIFA cubre el 90,6 % de los centros, pero las cifras de producción siguen sin ser extrapolables: los informes auditados corresponden a un subconjunto con historial de fiscalización.

#pagebreak()

// ============ 7. BIBLIOGRAFÍA ============
= Bibliografía

#bibliography("referencias.bib", title: none, style: "formato/apa-ifop.csl")

#pagebreak()

// ============ 8. ANEXOS ============
= Anexos

== 8.1. Estaciones por zona

El cuadro 10 lista, por zona de macrofauna, las estaciones de muestreo que la componen. Los códigos con prefijo L corresponden al seguimiento 2019–2025 (archivo A, estaciones 1–32 y sus réplicas); los prefijos A y M corresponden a marea roja (archivo B, 2023–2025). La distribución espacial se muestra en el Mapa 1.

#cuadro(
  table(
    columns: (2.6cm, 1.4cm, 13.0cm),
    align: (left, center, left),
    [Zona], [n], [Estaciones (código)],
    [Estuario], [8], [1, 2, L02, L02N1, L02N2, L02N3, L02N4, L03N1],
    [Reloncaví], [9], [3, 4, 5, 6, L01, L03, L04N2, L06N1, L06N2],
    [Calbuco], [2], [L04, L04N4],
    [Chacao], [2], [L04N3, L06],
    [Ancud], [1], [L05],
    [Hornopirén], [3], [L06N3, L06N4, L09N1],
    [Butachauques], [4], [8, L07, L08, L09],
    [Tenaun], [1], [L11],
    [Ayacara], [4], [7, 9, L10, L10N3],
    [Chaulinec], [3], [10, L13, L13N1],
    [Chiloé central], [1], [L12],
    [Desertores], [3], [11, L10N2, L14],
    [Quellón], [19], [L16, L16N1, L18, L18N2, L19, L19N1, L19N2, L19N3, L20, L20N1, L22, L22N1, L22N2, L22N3, L23, L23N1, L23N2, L24, L24N1],
    [Chaitén], [7], [12, 13, L17, L17N1, L17N2, L19N4, L25],
    [Guaitecas], [16], [A01, A02, A02N1, A03, A03N1, A05, A05N1, A05N2, A33, A34, A35N2, A35N3, A38N3, A38N4, L25N1],
    [Moraleda], [38], [14, 15, 16, A04N1, A06, A07, A08, A08N1, A08N2, A08N3, A09, A10, A11, A11N1, A12, A13, A14, A15, A18, A18N1, A18N2, A18N3, A18N4, A22, A23, A30, A30N1, A32N1, A35, A35N1, A36, A37, A38N1, A38N2, A39, A40, A41, A41N1],
    [Puyuhuapi], [13], [17, 18, 19, 20, A16, A16N1, A17, A19, A19N1, A19N2, A20, A20N1, A21],
    [Aysén], [42], [21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, A24, A25, A26, A27, A28, A29, A32, A42, A43, A44, A45, A47, A48, A48N1, A49, A49N1, A50, A50N1, A51, A51N1, A52, A53, A54, A55, A57, A59, A60, A62, M04, M05],
    [Natales], [42], [M01N, M02N, M03N, M06, M06N, M06N1, M06N2, M06N3, M06N4, M07, M07N, M07N1, M07N2, M07N3, M07N4, M07N5, M08, M08N1, M09, M09N1, M09N2, M10, M11, M12, M13, M13N1, M13N2, M14, M15, M16, M16N1, M17, M18, M20, M21, M22, M23, M24N, M24N1, M24N2, M24N3, M25N],
    [Pta. Arenas], [41], [M24, M25, M26, M27, M29, M29N1, M30, M31, M32, M33, M34, M34N1, M35, M36, M36N1, M36N2, M37, M37N1, M37N2, M38, M38N1, M39, M39C1, M39C3, M39D1, M39D2, M39N1, M39N2, M39N3, M39N4, M39N5, M40, M40N1, M41, M42, M43, M44, M44N1, M45, M46, M46N1],
  ),
  caption: [Estaciones de muestreo por zona de macrofauna (orden norte-sur). n = número de estaciones con al menos un cast procesado.],
)

#pagebreak()

== 8.2. Reproducibilidad del mapa

El Mapa 1 se puede reproducir con cualquier SIG a partir de informe/datos/mapa_reproducible.gpkg (capas zonas, estaciones, costa_gshhg_high) y informe/datos/acs_subpesca.gpkg. La capa costa_gshhg_high contiene la línea de costa de GSHHG (alta resolución, 6.493 segmentos) en EPSG:4326. El script salidas/figuras/mapa_estaciones_acs.py regenera el PNG a partir de esos archivos.

== 8.3. Anexo: archivos de salida y trazabilidad

Las cifras regionales y los conteos provienen de salidas/verificacion/cifras_informe.csv, generado por salidas/verificacion/cifras_informe.py. Los cuadros salen de los CSV de esa misma carpeta y las figuras de los scripts correspondientes. Ninguna cifra se estimó a ojo: el informe completo se contrastó contra esos archivos en la auditoría.

- salidas/perfiles_procesados/perfiles_procesados.csv: perfiles CTD procesados (140.787 filas).
- salidas/perfiles_procesados/promedio_anual_por_profundidad.csv: promedios anuales por zona×profundidad (16.759 filas).
- salidas/perfiles_procesados/ciclo_estacional_por_profundidad.csv: ajuste seno/coseno del ciclo anual (7.615 filas).
- salidas/perfiles_procesados/tendencias_anomalias_por_profundidad.csv: tendencias de anomalías (7.615 filas).
- salidas/perfiles_procesados/resumen_regional_por_profundidad.csv: métricas regionales por profundidad (349 filas).
- salidas/analisis_ambiental/estado_referencia_por_zona.csv: estado de referencia por zona (20 zonas).
- salidas/analisis_ambiental/trayectorias_cambio_por_zona.csv: tendencias por zona (20 zonas).
- salidas/analisis_serie_tiempo/resumen_tendencias_significativas.csv: 178 tendencias significativas.
- salidas/figuras/series_tiempo_fig.py: genera informe/figuras/series_tendencias_fondo.png.
- salidas/figuras/cobertura_temporal.py: genera informe/figuras/cobertura_temporal.png.
- salidas/verificacion/zonas_estaciones.csv: estaciones (código) por zona, orden norte-sur.
- salidas/verificacion/zonas_estaciones.py: genera el CSV anterior.
- informe/datos/mapa_reproducible.gpkg: capas zonas (20 polígonos, zona_mf), estaciones (259 puntos, zona_mf) y costa (línea Natural Earth 10 m), EPSG:4326. Reproduce el Mapa 1.
- informe/datos/acs_subpesca.gpkg: polígonos oficiales de ACS de SUBPESCA.
- `informe/datos/ne_10m_coastline.*`: línea de costa Natural Earth 10 m (shapefile).
- `informe/datos/gshhg_chile_high.*`: línea de costa GSHHG alta resolución (shapefile, 6.493 segmentos).
- informe/imagenes/logo_ifop_2.png: logo institucional IFOP.
- informe/imagenes/portada.png: imagen de fondo de portada y contraportada.
- salidas/figuras/empaquetar_mapa.py: genera el GPKG anterior a partir de las salidas del pipeline.
- salidas/oxigeno_conversion.py: añade oxigeno_mg_L (factor 1,429) y oxigeno_sat_pct (Weiss 1970) a los CSVs de fondo y perfiles.
- zonas_poligonos.py: genera salidas/figuras/zonas_macrofauna.gpkg (20 polígonos, orden norte-sur).
- salidas/analisis_por_estacion.py: tendencias por estación (fondo y 10 m), resumen y top. Genera las Figuras 3 a 7.
- fondo_ctd_por_zona.csv: registro de fondo (2.363 filas, 220 del archivo A y 2.143 del archivo B).
- perfiles_procesados.py, reconstruir_ctd.py, salidas/analisis_ambiental/analisis_estado_referencia.py: scripts reproducibles.
- mapa_estaciones_acs.png: mapa de estaciones y zonas ACS.
