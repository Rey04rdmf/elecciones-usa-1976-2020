"""Genera presentacion_ejercicio_votaciones.html siguiendo los principios de frontend-slides:
- Stage fijo 1920x1080 (16:9) escalado uniformemente al viewport
- viewport-base.css completo embebido
- Transiciones suaves por .active/.visible (visibility/opacity)
- Navegación por teclado (ArrowLeft, ArrowRight, Space) y botones externos
- Gráficos PNG reales embebidos como data URI base64 (100% autocontenido)
- Soporte print-to-PDF (1 diapositiva por página)
"""
import base64
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "resumen_president.json"
GRAFICOS_DIR = BASE_DIR / "graficos"
OUT_HTML = BASE_DIR / "presentacion_ejercicio_votaciones.html"

VIEWPORT_BASE_CSS = """
html, body { width: 100%; height: 100%; margin: 0; overflow: hidden; background: var(--stage-bg, #070b14); }
.deck-viewport { position: fixed; inset: 0; overflow: hidden; background: var(--stage-bg, #070b14); }
.deck-stage { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: hidden; transform-origin: 0 0; background: var(--slide-bg, #f8fafc); }
.slide { position: absolute; inset: 0; width: 1920px; height: 1080px; overflow: hidden; display: block; visibility: hidden; opacity: 0; pointer-events: none; transition: opacity 320ms ease, visibility 320ms ease; }
.slide.active, .slide.visible { visibility: visible; opacity: 1; pointer-events: auto; z-index: 1; }
img, video, canvas, svg { max-width: 100%; max-height: 100%; }
.deck-controls { position: fixed; left: 50%; bottom: 18px; transform: translateX(-50%); z-index: 1000; }
@media print {
  html, body { width: 1920px; height: auto; overflow: visible; background: #fff; }
  .deck-viewport { position: static; overflow: visible; background: #fff; }
  .deck-stage { position: static; width: auto; height: auto; transform: none !important; background: none; }
  .slide { position: relative; display: block !important; visibility: visible !important; opacity: 1 !important; pointer-events: auto !important; width: 1920px; height: 1080px; break-after: page; page-break-after: always; }
  .slide:last-child { break-after: auto; page-break-after: auto; }
  .deck-controls { display: none !important; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
"""


def b64_png(name: str) -> str:
    p = GRAFICOS_DIR / name
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def main():
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    img_trend = b64_png("01_evolucion_voto_nacional.png")
    img_swing = b64_png("02_swing_states_2020.png")
    img_heat = b64_png("03_heatmap_estados_1976_2020.png")

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>Presentación — Análisis Electoral EE. UU. (1976–2020)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=Fira+Code:wght@400;500;600&family=Fira+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {{
    --stage-bg: #070b14;
    --navy: #0b1220;
    --navy-2: #111c33;
    --paper: #f8fafc;
    --ink: #0f172a;
    --muted: #475569;
    --line: #cbd5e1;
    --dem: #1d4ed8;
    --rep: #dc2626;
    --amber: #d97706;
    --ok: #15803d;
    --font-display: "Archivo", -apple-system, BlinkMacSystemFont, sans-serif;
    --font-body: "Fira Sans", -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: "Fira Code", ui-monospace, monospace;
  }}

  /* === MANDATORY VIEWPORT BASE === */
  {VIEWPORT_BASE_CSS}

  /* === SLIDE BASE === */
  .slide {{
    font-family: var(--font-body);
    color: var(--ink);
    background: var(--paper);
  }}
  .slide.dark {{
    background: radial-gradient(circle at 85% 20%, #1d4ed826 0%, transparent 45%),
                radial-gradient(circle at 12% 85%, #dc262624 0%, transparent 42%),
                var(--navy);
    color: #f8fafc;
  }}
  .pad {{
    position: absolute; inset: 0;
    padding: 76px 96px 86px 96px;
    display: flex; flex-direction: column;
  }}
  .slide-meta {{
    display: flex; justify-content: space-between; align-items: center;
    font-family: var(--font-mono); font-size: 18px; letter-spacing: 0.06em;
    text-transform: uppercase; color: var(--muted);
    padding-bottom: 18px; border-bottom: 2px solid var(--line); margin-bottom: 42px;
  }}
  .slide.dark .slide-meta {{ color: #94a3b8; border-color: #24324a; }}
  .sec-num {{ color: var(--dem); font-weight: 600; margin-right: 12px; }}
  .slide.dark .sec-num {{ color: #60a5fa; }}

  h1.hero-title {{
    font-family: var(--font-display); font-size: 86px; font-weight: 800; line-height: 1.02;
    letter-spacing: -0.025em; margin: 0 0 28px 0; max-width: 1400px;
  }}
  h2.title {{
    font-family: var(--font-display); font-size: 52px; font-weight: 700; line-height: 1.08;
    letter-spacing: -0.02em; margin: 0 0 14px 0;
  }}
  p.lead {{ font-size: 28px; color: #cbd5e1; max-width: 1180px; line-height: 1.45; margin: 0; }}
  p.sub {{ font-size: 24px; color: var(--muted); margin: 0 0 34px 0; }}

  .footer-bar {{
    position: absolute; left: 96px; right: 96px; bottom: 30px;
    display: flex; justify-content: space-between; font-family: var(--font-mono);
    font-size: 15px; color: #64748b;
  }}
  .slide.dark .footer-bar {{ color: #64748b; }}

  /* === CARDS & GRIDS === */
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 24px; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 36px; }}
  .card {{
    background: #fff; border: 1.5px solid #e2e8f0; border-radius: 16px; padding: 30px 32px;
    box-shadow: 0 4px 18px rgba(15, 23, 42, 0.04);
  }}
  .card-dark {{
    background: rgba(255,255,255,0.05); border: 1.5px solid rgba(255,255,255,0.12);
    border-radius: 16px; padding: 28px 30px;
  }}
  .stat-big {{
    font-family: var(--font-mono); font-size: 56px; font-weight: 600; line-height: 1.05;
    margin: 0 0 10px 0; letter-spacing: -0.02em;
  }}
  .stat-lbl {{ font-size: 19px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .stat-note {{ font-size: 18px; color: var(--muted); margin-top: 8px; line-height: 1.35; }}

  /* === PIPELINE (STACK-DIAGRAM STYLE) === */
  .pipeline {{
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
    margin-top: 26px; padding: 40px 36px;
    background-color: #ffffff;
    background-image: radial-gradient(#cbd5e1 1px, transparent 1px);
    background-size: 24px 24px;
    border: 1.5px solid #cbd5e1; border-radius: 18px;
  }}
  .node {{
    flex: 1; background: #fff; border: 2px solid #0f172a; border-radius: 14px;
    padding: 26px 22px; min-height: 210px; display: flex; flex-direction: column;
    justify-content: space-between; box-shadow: 6px 6px 0 #0f172a14;
  }}
  .node.accent {{ border-color: var(--dem); background: #eff6ff; }}
  .node-tag {{ font-family: var(--font-mono); font-size: 15px; font-weight: 600; color: var(--dem); text-transform: uppercase; }}
  .node-title {{ font-family: var(--font-display); font-size: 25px; font-weight: 700; margin: 10px 0 8px; }}
  .node-desc {{ font-size: 18px; color: var(--muted); line-height: 1.35; }}
  .arrow {{ font-family: var(--font-mono); font-size: 38px; color: var(--dem); font-weight: 700; flex: 0 0 auto; }}

  /* === TABLES === */
  table.tbl {{ width: 100%; border-collapse: collapse; font-size: 21px; background: #fff; border-radius: 14px; overflow: hidden; border: 1.5px solid #e2e8f0; }}
  table.tbl th {{ background: #0f172a; color: #fff; text-align: left; padding: 16px 22px; font-size: 17px; font-family: var(--font-mono); text-transform: uppercase; letter-spacing: 0.04em; }}
  table.tbl td {{ padding: 15px 22px; border-bottom: 1px solid #e2e8f0; }}
  table.tbl tr:last-child td {{ border-bottom: none; }}
  .badge {{ display: inline-block; padding: 4px 12px; border-radius: 99px; font-family: var(--font-mono); font-size: 15px; font-weight: 600; }}
  .b-ok {{ background: #dcfce7; color: #166534; }}
  .b-warn {{ background: #fef3c7; color: #92400e; }}

  /* === IMAGE FRAMES === */
  .img-frame {{
    background: #fff; border: 1.5px solid #cbd5e1; border-radius: 16px;
    padding: 16px; display: flex; align-items: center; justify-content: center;
    box-shadow: 0 6px 22px rgba(15,23,42,0.06);
  }}
  .img-frame img {{ width: 100%; height: 100%; object-fit: contain; }}

  /* === CONTROLS (outside slide system) === */
  .deck-controls {{
    display: flex; align-items: center; gap: 14px;
    background: rgba(15, 23, 42, 0.88); backdrop-filter: blur(8px);
    padding: 8px 16px; border-radius: 99px; border: 1px solid rgba(255,255,255,0.16);
    color: #fff; font-family: var(--font-mono); font-size: 13px;
  }}
  .deck-controls button {{
    background: rgba(255,255,255,0.12); color: #fff; border: none;
    border-radius: 99px; width: 32px; height: 32px; cursor: pointer;
    font-size: 16px; display: grid; place-items: center;
  }}
  .deck-controls button:hover {{ background: rgba(255,255,255,0.24); }}
  .dots {{ display: flex; gap: 6px; }}
  .dot-btn {{ width: 9px; height: 9px; border-radius: 99px; background: rgba(255,255,255,0.3); border: none; padding: 0; cursor: pointer; }}
  .dot-btn.active {{ background: #60a5fa; width: 22px; }}
</style>
</head>
<body>

<div class="deck-viewport">
  <div class="deck-stage" id="stage">

    <!-- SLIDE 1: PORTADA -->
    <section class="slide dark active">
      <div class="pad" style="justify-content:space-between;">
        <div class="slide-meta">
          <span>PROY-CV-VOTACIONES-001 · PROYECTO 1</span>
          <span>IFTS N.º 33 · CIENCIA DE DATOS E IA</span>
        </div>
        <div>
          <div style="display:inline-flex;gap:10px;align-items:center;margin-bottom:28px;font-family:var(--font-mono);font-size:19px;color:#93c5fd;text-transform:uppercase;letter-spacing:0.08em;">
            <span style="width:12px;height:12px;background:#3b82f6;border-radius:2px;"></span>
            <span>Auditoría, Modelado &amp; Visualización Electoral</span>
          </div>
          <h1 class="hero-title">Elecciones Presidenciales<br>EE. UU. (1976–2020)</h1>
          <p class="lead">Síntesis ejecutiva del ejercicio práctico para perfil de pasantía en Análisis y Ciencia de Datos: limpieza auditable, esquema estrella en SQLite y visualización ejecutiva de competitividad estatal.</p>
        </div>
        <div class="grid-4">
          <div class="card-dark"><div class="stat-big" style="color:#60a5fa;">4,287</div><div class="stat-lbl" style="color:#cbd5e1;">Registros auditados</div></div>
          <div class="card-dark"><div class="stat-big" style="color:#f8fafc;">12</div><div class="stat-lbl" style="color:#cbd5e1;">Elecciones (1976–2020)</div></div>
          <div class="card-dark"><div class="stat-big" style="color:#f87171;">51</div><div class="stat-lbl" style="color:#cbd5e1;">Jurisdicciones (50 + DC)</div></div>
          <div class="card-dark"><div class="stat-big" style="color:#fbbf24;">1.34B</div><div class="stat-lbl" style="color:#cbd5e1;">Votos populares acum.</div></div>
        </div>
      </div>
      <div class="footer-bar"><span>Reinaldo Márquez · Portfolio Data Analytics</span><span>01 / 07</span></div>
    </section>

    <!-- SLIDE 2: METODOLOGÍA & PIPELINE -->
    <section class="slide">
      <div class="pad">
        <div class="slide-meta">
          <span><span class="sec-num">01</span>METODOLOGÍA Y ARQUITECTURA</span>
          <span>PUNTOS 0, 1 Y 2 INTEGRADOS</span>
        </div>
        <h2 class="title">Un flujo simple, reproducible y auditable</h2>
        <p class="sub">Se adaptó la plantilla de trabajo previa (negocio → BD/DW → calidad → visualización) al dataset <code>1976-2020-president.csv</code>, sin sobre-ingeniería.</p>

        <div class="pipeline">
          <div class="node">
            <div class="node-tag">Entrada · Raw</div>
            <div>
              <div class="node-title">CSV Oficial</div>
              <div class="node-desc"><code>1976-2020-president.csv</code><br>4,287 filas × 15 columnas. Voto popular estatal.</div>
            </div>
          </div>
          <div class="arrow">→</div>
          <div class="node accent">
            <div class="node-tag">Punto 2 · Calidad</div>
            <div>
              <div class="node-title">Perfilado Python</div>
              <div class="node-desc">Nulos, duplicados, escapes <code>""</code>, <code>writein</code> y cuadre aritmético por año–estado.</div>
            </div>
          </div>
          <div class="arrow">→</div>
          <div class="node">
            <div class="node-tag">Punto 1 · DBA</div>
            <div>
              <div class="node-title">SQLite Estrella</div>
              <div class="node-desc"><code>WAL</code> + <code>FK</code> + <code>CHECK</code>.<br>3 dimensiones, 1 hecho y 3 vistas SQL.</div>
            </div>
          </div>
          <div class="arrow">→</div>
          <div class="node accent">
            <div class="node-tag">Punto 0 · BI</div>
            <div>
              <div class="node-title">Visualización</div>
              <div class="node-desc">Dashboard HTML interactivo offline + 3 PNGs para GitHub / CV.</div>
            </div>
          </div>
        </div>

        <div class="grid-3" style="margin-top:34px;">
          <div class="card"><div class="stat-lbl" style="color:var(--dem);">Granularidad atómica</div><p style="font-size:21px;margin:10px 0 0;">1 fila = 1 candidato / partido en 1 estado y 1 elección.</p></div>
          <div class="card"><div class="stat-lbl" style="color:var(--rep);">Aclaración de dominio</div><p style="font-size:21px;margin:10px 0 0;">Mide <strong>voto popular</strong>, no votos del Colegio Electoral.</p></div>
          <div class="card"><div class="stat-lbl" style="color:var(--ok);">Cero datos inventados</div><p style="font-size:21px;margin:10px 0 0;">Los faltantes se documentan y etiquetan sin imputar ficciones.</p></div>
        </div>
      </div>
      <div class="footer-bar"><span>01_analisis_president.py · 03_generar_dashboard_pro.py</span><span>02 / 07</span></div>
    </section>

    <!-- SLIDE 3: AUDITORÍA DE CALIDAD -->
    <section class="slide">
      <div class="pad">
        <div class="slide-meta">
          <span><span class="sec-num">02</span>AUDITORÍA DE CALIDAD DE DATOS</span>
          <span>CONFIABILIDAD ANTES DE GRAFICAR</span>
        </div>
        <h2 class="title">Integridad aritmética 100% y anomalías controladas</h2>
        <p class="sub">Antes de construir cualquier KPI se verificaron llaves, rangos y cuadre exacto en los <strong>612 pares año–estado</strong>.</p>

        <table class="tbl">
          <thead>
            <tr><th>Chequeo de Calidad</th><th>Resultado Verificado</th><th>Estado</th><th>Decisión / Tratamiento</th></tr>
          </thead>
          <tbody>
            <tr><td>Duplicados exactos</td><td style="font-family:var(--font-mono);"><strong>0</strong> de 4,287 filas</td><td><span class="badge b-ok">OK</span></td><td>Sin riesgo de doble conteo.</td></tr>
            <tr><td>Votos negativos</td><td style="font-family:var(--font-mono);"><strong>0</strong> registros</td><td><span class="badge b-ok">OK</span></td><td>Blindado con <code>CHECK (votos &gt;= 0)</code>.</td></tr>
            <tr><td>Cuadre <code>totalvotes</code> vs. suma</td><td style="font-family:var(--font-mono);"><strong>0</strong> discrepancias / 612</td><td><span class="badge b-ok">OK</span></td><td>Consistencia exacta en todas las elecciones.</td></tr>
            <tr><td>Columna <code>notes</code> vacía</td><td style="font-family:var(--font-mono);"><strong>4,287</strong> (100%)</td><td><span class="badge b-warn">REVISAR</span></td><td>Descartada de métricas y gráficos BI.</td></tr>
            <tr><td><code>candidate</code> / <code>party_detailed</code> nulos</td><td style="font-family:var(--font-mono);"><strong>287</strong> / <strong>456</strong></td><td><span class="badge b-warn">NORMALIZAR</span></td><td>Etiquetados como <code>NO ESPECIFICADO</code> + flag.</td></tr>
            <tr><td><code>writein = NA</code> (Maryland 2020)</td><td style="font-family:var(--font-mono);"><strong>3</strong> filas (líneas 4013–4015)</td><td><span class="badge b-warn">DOCUMENTADO</span></td><td>Incluye 18,045 votos sin nombre preservados.</td></tr>
            <tr><td>Escapes de comillas dobles (<code>""</code>)</td><td style="font-family:var(--font-mono);"><strong>333</strong> filas</td><td><span class="badge b-warn">LIMPIADO</span></td><td>Sanitizadas al cargar en SQLite.</td></tr>
          </tbody>
        </table>
      </div>
      <div class="footer-bar"><span>Base: president_1976_2020.db · Vista vw_auditoria_totales</span><span>03 / 07</span></div>
    </section>

    <!-- SLIDE 4: MODELO DE DATOS SQLITE -->
    <section class="slide">
      <div class="pad">
        <div class="slide-meta">
          <span><span class="sec-num">03</span>MODELO DE DATOS (SQLITE 3)</span>
          <span>ESQUEMA ESTRELLA SIMPLE</span>
        </div>
        <h2 class="title">Separación clara entre dimensiones y hechos</h2>
        <p class="sub">Persistencia limpia con <code>PRAGMA journal_mode = WAL</code>, claves foráneas activas y 3 vistas SQL listas para consumo BI.</p>

        <div style="flex:1;display:grid;grid-template-columns:1.35fr 0.9fr;gap:36px;align-items:center;">
          <div class="card" style="padding:26px;background-image:radial-gradient(#e2e8f0 1px,transparent 1px);background-size:20px 20px;">
            <svg viewBox="0 0 920 500" style="width:100%;height:auto;display:block;">
              <!-- Connections -->
              <line x1="250" y1="90" x2="360" y2="210" stroke="#1d4ed8" stroke-width="3"/>
              <line x1="250" y1="250" x2="360" y2="250" stroke="#1d4ed8" stroke-width="3"/>
              <line x1="250" y1="410" x2="360" y2="290" stroke="#1d4ed8" stroke-width="3"/>
              <!-- dim_eleccion -->
              <rect x="20" y="30" width="230" height="120" rx="12" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2.5"/>
              <text x="40" y="64" font-family="Fira Code, monospace" font-size="16" font-weight="700" fill="#1e40af">dim_eleccion</text>
              <line x1="20" y1="78" x2="250" y2="78" stroke="#93c5fd" stroke-width="1.5"/>
              <text x="40" y="106" font-family="Fira Code, monospace" font-size="14" fill="#0f172a">PK year (12)</text>
              <text x="40" y="130" font-family="Fira Code, monospace" font-size="14" fill="#475569">   office</text>
              <!-- dim_estado -->
              <rect x="20" y="185" width="230" height="130" rx="12" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2.5"/>
              <text x="40" y="218" font-family="Fira Code, monospace" font-size="16" font-weight="700" fill="#1e40af">dim_estado</text>
              <line x1="20" y1="232" x2="250" y2="232" stroke="#93c5fd" stroke-width="1.5"/>
              <text x="40" y="258" font-family="Fira Code, monospace" font-size="14" fill="#0f172a">PK id_estado (51)</text>
              <text x="40" y="280" font-family="Fira Code, monospace" font-size="14" fill="#475569">   state_po, state_name</text>
              <text x="40" y="302" font-family="Fira Code, monospace" font-size="14" fill="#475569">   state_fips</text>
              <!-- dim_partido -->
              <rect x="20" y="350" width="230" height="120" rx="12" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2.5"/>
              <text x="40" y="384" font-family="Fira Code, monospace" font-size="16" font-weight="700" fill="#1e40af">dim_partido</text>
              <line x1="20" y1="398" x2="250" y2="398" stroke="#93c5fd" stroke-width="1.5"/>
              <text x="40" y="426" font-family="Fira Code, monospace" font-size="14" fill="#0f172a">PK id_partido (4)</text>
              <text x="40" y="450" font-family="Fira Code, monospace" font-size="14" fill="#475569">   party_simplified</text>
              <!-- fact table -->
              <rect x="360" y="100" width="530" height="300" rx="14" fill="#0f172a" stroke="#1d4ed8" stroke-width="3"/>
              <text x="390" y="142" font-family="Fira Code, monospace" font-size="19" font-weight="700" fill="#60a5fa">fact_votos_presidenciales (4,287 filas)</text>
              <line x1="360" y1="160" x2="890" y2="160" stroke="#334155" stroke-width="1.5"/>
              <text x="390" y="196" font-family="Fira Code, monospace" font-size="15" fill="#f8fafc">PK id_registro</text>
              <text x="390" y="226" font-family="Fira Code, monospace" font-size="15" fill="#93c5fd">FK year · id_estado · id_partido</text>
              <text x="390" y="256" font-family="Fira Code, monospace" font-size="15" fill="#cbd5e1">   candidate · candidate_raw_null</text>
              <text x="390" y="286" font-family="Fira Code, monospace" font-size="15" fill="#cbd5e1">   party_detailed · writein</text>
              <text x="390" y="316" font-family="Fira Code, monospace" font-size="15" fill="#fbbf24">   candidatevotes (CHECK &gt;= 0)</text>
              <text x="390" y="346" font-family="Fira Code, monospace" font-size="15" fill="#fbbf24">   totalvotes_estado (CHECK &gt;= 0)</text>
              <text x="390" y="376" font-family="Fira Code, monospace" font-size="15" fill="#94a3b8">   notes</text>
            </svg>
          </div>
          <div style="display:flex;flex-direction:column;gap:22px;">
            <div class="card">
              <div class="stat-lbl" style="color:var(--dem);">vw_voto_nacional_anio</div>
              <p style="font-size:20px;margin:8px 0 0;color:var(--muted);">Votos y porcentaje nacional por partido en cada elección (window function).</p>
            </div>
            <div class="card">
              <div class="stat-lbl" style="color:var(--dem);">vw_voto_estado_partido</div>
              <p style="font-size:20px;margin:8px 0 0;color:var(--muted);">Base agregada para <em>swing states</em>, <em>flips</em> y mapa de calor 51×12.</p>
            </div>
            <div class="card">
              <div class="stat-lbl" style="color:var(--ok);">vw_auditoria_totales</div>
              <p style="font-size:20px;margin:8px 0 0;color:var(--muted);">Control automático de cuadre aritmético (0 filas devueltas = 100% íntegro).</p>
            </div>
          </div>
        </div>
      </div>
      <div class="footer-bar"><span>Modelo dimensional 1-hop (Kimball) en SQLite 3</span><span>04 / 07</span></div>
    </section>

    <!-- SLIDE 5: TENDENCIA NACIONAL -->
    <section class="slide">
      <div class="pad">
        <div class="slide-meta">
          <span><span class="sec-num">04</span>HALLAZGOS · TENDENCIA NACIONAL</span>
          <span>1976 – 2020</span>
        </div>
        <h2 class="title">Crecimiento +94.3% y polarización tras el pico de 1992</h2>
        <div style="flex:1;display:grid;grid-template-columns:1.55fr 0.75fr;gap:34px;margin-top:20px;align-items:center;">
          <div class="img-frame" style="height:680px;">
            <img src="{img_trend}" alt="Evolución del voto popular nacional 1976-2020">
          </div>
          <div style="display:flex;flex-direction:column;gap:24px;">
            <div class="card">
              <div class="stat-big" style="color:var(--ink);">+94.3%</div>
              <div class="stat-lbl">Crecimiento voto popular</div>
              <div class="stat-note">De 81.6M (1976) a 158.5M (2020).</div>
            </div>
            <div class="card">
              <div class="stat-big" style="color:var(--amber);">20.02%</div>
              <div class="stat-lbl">Pico 3ros partidos (1992)</div>
              <div class="stat-note">Luego cae a 10.47% (1996) y 1.92% (2020).</div>
            </div>
            <div class="card">
              <div class="stat-big" style="color:var(--dem);">4.44 pp</div>
              <div class="stat-lbl">Margen nacional 2020</div>
              <div class="stat-note">DEM 51.26% vs. REP 46.82%.</div>
            </div>
          </div>
        </div>
      </div>
      <div class="footer-bar"><span>Gráfico 01 · Tendencia nacional de voto popular</span><span>05 / 07</span></div>
    </section>

    <!-- SLIDE 6: COMPETITIVIDAD & MAPA 51x12 -->
    <section class="slide">
      <div class="pad">
        <div class="slide-meta">
          <span><span class="sec-num">05</span>HALLAZGOS · GEOGRAFÍA ELECTORAL</span>
          <span>SWING STATES &amp; REALINEACIÓN</span>
        </div>
        <h2 class="title">Dónde se definen realmente las elecciones</h2>
        <div style="flex:1;display:grid;grid-template-columns:1.05fr 0.95fr;gap:30px;margin-top:18px;align-items:stretch;">
          <div style="display:flex;flex-direction:column;gap:20px;">
            <div class="img-frame" style="height:445px;">
              <img src="{img_swing}" alt="Top 12 Swing States 2020">
            </div>
            <div class="grid-3">
              <div class="card" style="padding:22px;">
                <div class="stat-big" style="font-size:38px;color:var(--dem);">GA 0.24 pp</div>
                <div class="stat-note">Más reñido en 2020 (AZ 0.31, WI 0.63).</div>
              </div>
              <div class="card" style="padding:22px;">
                <div class="stat-big" style="font-size:38px;color:var(--rep);">FL 0.01 pp</div>
                <div class="stat-note">Más reñido histórico (2000).</div>
              </div>
              <div class="card" style="padding:22px;">
                <div class="stat-big" style="font-size:38px;color:var(--amber);">FL · OH (5)</div>
                <div class="stat-note">Estados con más <em>flips</em> 1976–2020.</div>
              </div>
            </div>
          </div>
          <div class="img-frame" style="height:680px;">
            <img src="{img_heat}" alt="Mapa de calor 51 jurisdicciones x 12 elecciones">
          </div>
        </div>
      </div>
      <div class="footer-bar"><span>Gráficos 02 y 03 · Margen estatal y matriz 51×12</span><span>06 / 07</span></div>
    </section>

    <!-- SLIDE 7: CIERRE / VALOR PARA EL CV -->
    <section class="slide dark">
      <div class="pad" style="justify-content:space-between;">
        <div class="slide-meta">
          <span><span class="sec-num">06</span>CONCLUSIONES Y VALOR PROFESIONAL</span>
          <span>LISTO PARA CV Y ENTREVISTA</span>
        </div>
        <div>
          <h2 class="title" style="font-size:62px;max-width:1400px;">Qué demuestra este ejercicio en una entrevista de datos</h2>
          <p class="lead" style="margin-top:12px;">En pocas horas se transformó un CSV crudo en un análisis verificable, con criterios de calidad, SQL limpio y visualización ejecutiva interactiva.</p>
        </div>
        <div class="grid-3">
          <div class="card-dark">
            <div class="stat-lbl" style="color:#60a5fa;">01 · Rigor y Calidad</div>
            <p style="font-size:23px;line-height:1.45;margin:14px 0 0;">No se asume que los datos están limpios: auditoría de sumas, nulos en <code>writein</code> y comillas mal escapadas antes de concluir.</p>
          </div>
          <div class="card-dark">
            <div class="stat-lbl" style="color:#fbbf24;">02 · Ingeniería Práctica</div>
            <p style="font-size:23px;line-height:1.45;margin:14px 0 0;">Esquema estrella minimalista en SQLite con integridad referencial y vistas listas para BI (o Looker Studio / Power BI).</p>
          </div>
          <div class="card-dark">
            <div class="stat-lbl" style="color:#4ade80;">03 · Comunicación Visual</div>
            <p style="font-size:23px;line-height:1.45;margin:14px 0 0;">Matriz 51×12 + dashboard HTML interactivo con filtro por año y detalle por estado, sin depender de servidores ni mapas pesados.</p>
          </div>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;border-top:1px solid #24324a;padding-top:24px;font-family:var(--font-mono);font-size:18px;color:#94a3b8;">
          <span>Reinaldo Márquez · IFTS N.º 33 (Ciencia de Datos e IA)</span>
          <span>Siguiente paso: exportar CV (ES / EN / PT / FR) y publicar en GitHub</span>
        </div>
      </div>
      <div class="footer-bar"><span>Presentación autocontenida (16:9 · Ctrl+P para PDF)</span><span>07 / 07</span></div>
    </section>

  </div>
</div>

<!-- Controls outside stage -->
<div class="deck-controls" aria-label="Controles de presentación">
  <button id="prev" aria-label="Diapositiva anterior">‹</button>
  <div class="dots" id="dots"></div>
  <span id="counter">1 / 7</span>
  <button id="next" aria-label="Siguiente diapositiva">›</button>
</div>

<script>
const slides = [...document.querySelectorAll(".slide")];
const stage = document.getElementById("stage");
const counter = document.getElementById("counter");
const dotsWrap = document.getElementById("dots");
let idx = 0;

function fitStage() {{
  const s = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
  const tx = (window.innerWidth - 1920 * s) / 2;
  const ty = (window.innerHeight - 1080 * s) / 2;
  stage.style.transform = `translate(${{tx}}px, ${{ty}}px) scale(${{s}})`;
}}
window.addEventListener("resize", fitStage);
fitStage();

slides.forEach((_, i) => {{
  const b = document.createElement("button");
  b.className = "dot-btn" + (i === 0 ? " active" : "");
  b.setAttribute("aria-label", `Ir a diapositiva ${{i + 1}}`);
  b.addEventListener("click", () => go(i));
  dotsWrap.appendChild(b);
}});

function go(n) {{
  idx = (n + slides.length) % slides.length;
  slides.forEach((s, i) => s.classList.toggle("active", i === idx));
  [...dotsWrap.children].forEach((d, i) => d.classList.toggle("active", i === idx));
  counter.textContent = `${{idx + 1}} / ${{slides.length}}`;
}}

document.getElementById("prev").addEventListener("click", () => go(idx - 1));
document.getElementById("next").addEventListener("click", () => go(idx + 1));
document.addEventListener("keydown", e => {{
  if (e.key === "ArrowRight" || e.key === " " || e.key === "PageDown") {{ e.preventDefault(); go(idx + 1); }}
  if (e.key === "ArrowLeft" || e.key === "PageUp") {{ e.preventDefault(); go(idx - 1); }}
  if (e.key === "Home") go(0);
  if (e.key === "End") go(slides.length - 1);
}});
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Presentación generada en: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
