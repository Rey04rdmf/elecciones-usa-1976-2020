# Memoria de Trabajo — Ejercicio de Votaciones (`1976-2020-president.csv`)

**Proyecto:** `PROY-CV-VOTACIONES-001` (Proyecto 1 — CV orientado a Datos)  
**Plantilla aplicada:** Versión simple y práctica de **Punto 0** (negocio → DW/vistas → KPIs/visualización), **Punto 1** (SQLite limpio con integridad y vistas) y **Punto 2** (perfilado inductivo y auditoría de calidad).  
**Alcance:** Solo `archive/1976-2020-president.csv` (sin sobre-análisis ni datos inventados).

---

## 1. Comprensión Simple del Dominio y Granularidad (Punto 0)

- **Qué mide el dataset:** Resultados oficiales del voto popular presidencial en EE. UU. por estado y candidato entre **1976 y 2020** (12 elecciones, 50 estados + DC = **51 jurisdicciones**).
- **Granularidad atómica:** `1 fila = 1 candidato / partido en 1 estado y 1 elección` (**4,287 filas**, 15 columnas).
- **Aclaración de negocio clave:** Este dataset refleja **voto popular**, no votos del Colegio Electoral. Para explicar ganadores presidenciales reales, el nivel decisivo es el estado (margen `DEM% − REP%` y *swing states*).

---

## 2. Perfilado y Auditoría de Calidad (Punto 2)

| Chequeo | Resultado real | Acción / Criterio |
|---|---|---|
| Filas / columnas | `4,287 × 15` | Carga completa verificada. |
| Duplicados exactos | `0` | Sin doble conteo. |
| Votos negativos | `0` | Rango válido. |
| Cuadre `totalvotes` vs. `sum(candidatevotes)` | `0` discrepancias en `612` pares año–estado | Integridad aritmética **100%**. |
| `notes` nula | `4,287` (**100%**) | Descartable en capa analítica / BI. |
| `party_detailed` nulo | `456` (`10.6%`) | Normalizado a `NO ESPECIFICADO`. |
| `candidate` nulo | `287` (`6.7%`) | Agrupados / *write-in* sin nombre; marcado con flag `candidate_raw_null`. |
| `writein` nulo (`NA`) | `3` filas (2020, `MD`, líneas 4013–4015) | Detectado y preservado (`RALEY, ALBERT`: 32; `SCHAWLB, BENJAMIN`: 3; sin nombre: 18,045 votos). |
| Comillas dobles escapadas (`""`) | `333` filas | Limpiadas en ETL (ej. `BUBAR, BENJAMIN ""BEN""`). |

---

## 3. Modelo Simple en SQLite y Vistas (Punto 1)

Archivo generado: [`president_1976_2020.db`](president_1976_2020.db) (`PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON;`)
- **Dimensiones:** `dim_eleccion` (12 años), `dim_estado` (51 jurisdicciones incl. DC), `dim_partido` (4 categorías simplificadas: `DEMOCRAT`, `REPUBLICAN`, `LIBERTARIAN`, `OTHER`).
- **Tabla de hechos:** `fact_votos_presidenciales` (`4,287` filas con `CHECK` de no negatividad y FK estrictas).
- **Vistas SQL analíticas:**
  - `vw_voto_nacional_anio`: evolución del voto y `%` por partido y año.
  - `vw_voto_estado_partido`: agregación por elección, estado y partido.
  - `vw_auditoria_totales`: control automático de cuadre `totalvotes` vs. suma de candidatos.

---

## 4. Estrategia de Visualización (Práctica y Eficiente)

Dado que el objetivo principal es **visualizar de forma clara e inmediata**:

1. **Líneas (`01_evolucion_voto_nacional.png` / Gráfico 1 del HTML):** mejor opción para ver tendencia nacional y picos puntuales de terceros partidos (ej. **1992: 20.02%**).
2. **Barras horizontales (`02_swing_states_2020.png` / Gráfico 2 del HTML):** lectura rápida para rankings de competitividad (top estados con menor margen en puntos porcentuales).
3. **Mapa de calor divergente `51 × 12` (`03_heatmap_estados_1976_2020.png` / Gráfico 3 del HTML):** la forma más compacta de mostrar **44 años × 51 jurisdicciones** en una sola pantalla sin saturar con 51 líneas ni depender de librerías GIS pesadas. Con escala centrada en `0` (`Azul = DEM`, `Rojo = REP`), se ven de inmediato tanto *landslides* (1984) como realineaciones históricas (Sur/Appalachia) y zonas *swing* (2020).
4. **Doble formato práctico:**
   - **Dashboard HTML interactivo 100% offline** ([`dashboard_elecciones_usa.html`](dashboard_elecciones_usa.html)): se abre con doble clic, sin servidor ni CDN; incluye filtro por **Año** para los *swing states*, buscador para resaltar cualquier estado en el mapa de calor, *tooltips* y tabla de auditoría de calidad.
   - **PNGs estáticos** ([`graficos/`](graficos/)): listos para incrustar en un `README.md` de GitHub o adjuntar como muestra del CV.

*Alternativa futura si se quiere subir a la nube:* los mismos datos agregados de `president_1976_2020.db` pueden conectarse en 5 minutos a **Looker Studio** o **Power BI** si la oferta pide mapa geográfico tipo coropleta o tablero compartido por enlace.

---

## 5. Hallazgos Reales Principales

- **Volumen y crecimiento:** de **81.6M** votos (1976) a **158.5M** (2020) (**+94.3%**); acumulado **1,337,147,851 votos**.
- **Pico de terceros partidos:** **1992 (`20.02%`)** y **1996 (`10.47%`)**, frente a **`1.92%`** en 2020.
- **Resultado nacional 2020:** Demócrata **`51.26%`** vs. Republicano **`46.82%`** (`4.44 pp` de diferencia nacional).
- **Top 5 estados más reñidos en 2020:** `GA` (`+0.24 pp` DEM), `AZ` (`+0.31 pp` DEM), `WI` (`+0.63 pp` DEM), `PA` (`+1.16 pp` DEM), `NC` (`+1.35 pp` REP).
- **Más reñidos histórico (1976–2020):** `FL` 2000 (`0.01 pp` REP), `NM` 2000 (`0.06 pp` DEM), `MO` 2008 (`0.13 pp` REP).
- **Estados con más cambios de partido (*flips*, 1976–2020):** `FL` (`5`), `OH` (`5`), `GA` (`4`), `IA` (`4`), `PA` (`4`).

---

## 6. Viñetas Listas para el CV (Cifras Verificadas)

- Audité y modelé **4,287 registros** de elecciones presidenciales de EE. UU. (`1976–2020`, `51` jurisdicciones, **1.34B votos**) en **SQLite 3** (esquema estrella simple con `FK`, `CHECK` y vistas analíticas), verificando **0 duplicados** y **0 discrepancias** de suma en `612` pares año–estado.
- Detecté y documenté anomalías reales de calidad (`100%` nulos en `notes`, `3` registros `writein = NA` en MD 2020, `333` escapes de comillas) y construí un **dashboard HTML interactivo offline** + mapa de calor `51 × 12` para identificar *swing states* (`GA` `0.24 pp`, `AZ` `0.31 pp`, `WI` `0.63 pp` en 2020) y cambios históricos de partido (`FL` y `OH`: `5 flips`).

---

## 7. Archivos Generados

- [`01_analisis_president.py`](01_analisis_president.py) — perfilado, limpieza, SQLite + vistas y exportación JSON.
- [`02_generar_visualizaciones.py`](02_generar_visualizaciones.py) — inspección de anomalías, 3 PNGs y dashboard HTML interactivo.
- [`president_1976_2020.db`](president_1976_2020.db) — base SQLite limpia.
- [`resumen_president.json`](resumen_president.json) — métricas auditadas exportadas.
- [`dashboard_elecciones_usa.html`](dashboard_elecciones_usa.html) — tablero interactivo listo para abrir con doble clic.
- [`graficos/`](graficos/) — `01_evolucion_voto_nacional.png`, `02_swing_states_2020.png`, `03_heatmap_estados_1976_2020.png`.
