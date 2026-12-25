# Elecciones Presidenciales EE. UU. (1976–2020) — Auditoría, SQLite y Dashboard

Análisis exploratorio, control de calidad de datos, modelado dimensional simple en **SQLite 3** y visualización ejecutiva interactiva sobre el dataset histórico de voto popular presidencial en EE. UU. (**1976–2020**).

> **Demos en vivo (GitHub Pages):**
> - **Dashboard interactivo:** `https://rey04rdmf.github.io/elecciones-usa-1976-2020/dashboard_elecciones_usa.html`
> - **Presentación ejecutiva (7 slides 16:9):** `https://rey04rdmf.github.io/elecciones-usa-1976-2020/presentacion_ejercicio_votaciones.html`

## Resumen de métricas verificadas

| Indicador | Valor |
|---|---|
| Registros / columnas | **4,287 × 15** |
| Elecciones cubiertas | **12** (1976–2020) |
| Jurisdicciones | **51** (50 estados + D.C.) |
| Votos populares acumulados | **1,337,147,851** (81.6M en 1976 → 158.5M en 2020, **+94.3%**) |
| Duplicados exactos | **0** |
| Discrepancias `totalvotes` vs. suma | **0** en **612** pares año–estado |

## Calidad de datos (hallazgos reales)

- `notes`: **4,287** nulos (100%) — descartada de gráficos y KPIs.
- `party_detailed`: **456** nulos — normalizados como `NO ESPECIFICADO`.
- `candidate`: **287** nulos — preservados con bandera `candidate_raw_null`.
- `writein = NA`: **3** filas detectadas en Maryland 2020 (líneas 4013–4015, incl. 18,045 votos sin nombre).
- Escapes de comillas dobles (`""`): **333** filas sanitizadas en ETL.

> **Nota metodológica:** el dataset reporta **voto popular**, no votos del Colegio Electoral.

## Hallazgos clave

- **Pico de terceros partidos:** **1992 (20.02%)** y **1996 (10.47%)**, frente a **1.92%** en 2020.
- **Estados más reñidos en 2020:** `GA` (+0.24 pp DEM), `AZ` (+0.31 pp DEM), `WI` (+0.63 pp DEM), `PA` (+1.16 pp DEM), `NC` (+1.35 pp REP).
- **Más reñido histórico (1976–2020):** `FL` 2000 (+0.01 pp REP).
- **Más cambios de partido (*flips*):** `FL` (5), `OH` (5), `GA` (4), `IA` (4), `PA` (4).

## Visualizaciones estáticas

![Evolución del voto popular nacional](graficos/01_evolucion_voto_nacional.png)
![Top 12 Swing States 2020](graficos/02_swing_states_2020.png)
![Mapa de calor 51x12](graficos/03_heatmap_estados_1976_2020.png)

## Arquitectura y reproducción

```text
data/1976-2020-president.csv  ──►  01_analisis_president.py  ──►  president_1976_2020.db (WAL + FK + 3 vistas)
                                                              └──►  resumen_president.json
resumen_president.json        ──►  02_generar_visualizaciones.py  ──►  graficos/*.png
                              ──►  03_generar_dashboard_pro.py    ──►  dashboard_elecciones_usa.html
                              ──►  04_generar_diapositivas.py     ──►  presentacion_ejercicio_votaciones.html
```

```bash
python 01_analisis_president.py
python 02_generar_visualizaciones.py
python 03_generar_dashboard_pro.py
python 04_generar_diapositivas.py
```

## Autor
**Reinaldo Márquez** — Estudiante avanzado, Tecnicatura Superior en Ciencia de Datos e IA (IFTS N.º 33).
