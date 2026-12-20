# Reporte Maestro: Cobertura de Centros en Zonas de Macrofauna

**Producción real (SNIFA) vs Producción máxima autorizada (DS)**

**Fecha:** 2026-12-20
**Proyecto:** IFOP Seguimiento CTD / objetivo_4

## 1. Resumen ejecutivo

- Total de centros dentro de zonas de macrofauna: **1052**
- Centros con capacidad autorizada (DS): **394** (37.5%)
- Centros con producción real (SNIFA): **18** (1.7%)
- Centros con AMBOS datos (comparable directamente): **10** (1.0%)
- Centros con solo DS (falta producción real): **384**
- Centros con solo producción real (falta DS): **8**
- Centros sin ningún dato (falta ambos): **650**

## 2. Cobertura por zona

| zona_mf | total | con_DS | con_SNIFA | ambos | nada | %_ambos |
|---|---:|---:|---:|---:|---:|---:|
| Moraleda | 196 | 91 | 8 | 4 | 101 | 2.0% |
| Aysen | 187 | 77 | 5 | 3 | 108 | 1.6% |
| Guaitecas | 146 | 38 | 2 | 0 | 106 | 0.0% |
| Quellon | 56 | 21 | 1 | 1 | 35 | 1.8% |
| Butachauques | 53 | 7 | 0 | 0 | 46 | 0.0% |
| Pta. Arenas | 53 | 21 | 0 | 0 | 32 | 0.0% |
| Reloncavi | 46 | 0 | 0 | 0 | 46 | 0.0% |
| Chiloe central | 44 | 32 | 0 | 0 | 12 | 0.0% |
| Puyuhuapi | 40 | 30 | 1 | 1 | 10 | 2.5% |
| Natales | 38 | 15 | 0 | 0 | 23 | 0.0% |
| Hornopiren | 36 | 13 | 1 | 1 | 23 | 2.8% |
| Tenaun | 28 | 3 | 0 | 0 | 25 | 0.0% |
| Calbuco | 23 | 15 | 0 | 0 | 8 | 0.0% |
| Estuario | 22 | 0 | 0 | 0 | 22 | 0.0% |
| Ayacara | 21 | 12 | 0 | 0 | 9 | 0.0% |
| Chaulinec | 20 | 13 | 0 | 0 | 7 | 0.0% |
| Chaiten | 17 | 0 | 0 | 0 | 17 | 0.0% |
| Chacao | 16 | 6 | 0 | 0 | 10 | 0.0% |
| Desertores | 9 | 0 | 0 | 0 | 9 | 0.0% |
| Ancud | 1 | 0 | 0 | 0 | 1 | 0.0% |

## 3. Qué se necesita para completar el cuadro

### A. Capacidad autorizada (DS) para los centros que no la tienen
- 642 centros no tienen DS ni producción real.
- 384 centros tienen DS pero no producción real.
- La capacidad autorizada por centro en toneladas solo está disponible vía RCA (SNIFA), no en los IT_DAC de densidades (esos solo tienen peces a sembrar).

### B. Producción real (SNIFA) para los centros que no la tienen
- 1034 centros no tienen producción real de SNIFA.
- Se requiere consultar SNIFA centro por centro (endpoint UnidadFiscalizable) o descargar más PDFs de fiscalización.

## 4. Archivo de salida

- `salidas/verificacion/snifa/cobertura_maestra_centros_zona.csv` — listado completo de centros en zonas de macrofauna con estado de cobertura.

## 5. Próximos pasos

1. La otra IA (SMITH) está explorando SNIFA vía `/UnidadFiscalizable` para obtener producción autorizada por centro en toneladas.
2. Cuando tenga esos datos, se integran al cruce maestro por `codigo_centro` (= RNA).
3. También se necesita persistencia del listado oficial de concesiones SUBPESCA (ya identificado: 1.283 de 1.292 códigos coinciden).
4. Una vez completados ambos lados, se regenera el reporte final y se compila el informe Typst.
