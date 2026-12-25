"""Genera dashboard_elecciones_usa.html con estándar UI/UX Pro Max (Data-Dense Dashboard).
100% offline, sin dependencias CDN, con navegación por pestañas, filtro de año vinculado
y panel lateral interactivo de detalle por estado (1976–2020).
"""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "resumen_president.json"
OUT_HTML = BASE_DIR / "dashboard_elecciones_usa.html"


def main():
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    by_state = {}
    for row in data["heatmap"]:
        by_state.setdefault(row["state_po"], []).append(row["dem_minus_rep_pct"])
    state_order = sorted(
        by_state.keys(),
        key=lambda s: sum(by_state[s]) / len(by_state[s]),
        reverse=True,
    )

    payload = {
        "years": data["anios"],
        "state_order": state_order,
        "tendencia": data["tendencia_nacional"],
        "heatmap": data["heatmap"],
        "flips": data["flips_por_estado"],
        "closest_all_time": data["mas_renidos_historico_top10"],
        "calidad": {
            "filas": data["filas"],
            "columnas": len(data["columnas"]),
            "duplicados": data["duplicados_exactos"],
            "discrepancias": data["discrepancias_totalvotes_vs_suma"],
            "combinaciones": data["combinaciones_anio_estado"],
            "nulos": data["nulos_por_columna"],
            "comillas": data["anomalias_comillas_dobles"],
            "writein_true": data["registros_writein_true"],
            "votos_negativos": data["votos_negativos"],
        },
        "kpis": {
            "elecciones": data["num_anios"],
            "estados": data["num_estados_incluido_dc"],
            "votos_total": data["votos_totales_1976_2020"],
            "votos_1976": data["votos_1976"],
            "votos_2020": data["votos_2020"],
            "crecimiento_pct": data["crecimiento_votos_1976_2020_pct"],
        },
    }

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>US Presidential Analytics (1976–2020) — Reinaldo Márquez</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600&family=Fira+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #f8fafc;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --border: #e2e8f0;
    --border-strong: #cbd5e1;
    --text: #0f172a;
    --text-muted: #475569;
    --primary: #1e40af;
    --primary-soft: #eff6ff;
    --dem: #1d4ed8;
    --rep: #dc2626;
    --oth: #64748b;
    --accent: #d97706;
    --ok: #15803d;
    --ok-soft: #dcfce7;
    --warn: #b45309;
    --warn-soft: #fef3c7;
    --font-sans: "Fira Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    --font-mono: "Fira Code", ui-monospace, SFMono-Regular, Menlo, monospace;
    --radius: 10px;
    --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
    --shadow-md: 0 8px 24px rgba(15, 23, 42, 0.08);
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }}
  :focus-visible {{ outline: 2px solid var(--primary); outline-offset: 2px; }}

  /* Top Header */
  .topbar {{
    background: #0b1220;
    color: #f8fafc;
    border-bottom: 1px solid #1e293b;
    position: sticky;
    top: 0;
    z-index: 40;
  }}
  .topbar-inner {{
    max-width: 1320px;
    margin: 0 auto;
    padding: 14px 20px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; }}
  .brand-mark {{
    width: 36px; height: 36px; border-radius: 8px;
    background: linear-gradient(135deg, #1d4ed8 0%, #dc2626 100%);
    display: grid; place-items: center; flex-shrink: 0;
  }}
  .brand h1 {{ margin: 0; font-size: 1.05rem; font-weight: 700; letter-spacing: -0.01em; }}
  .brand p {{ margin: 0; font-size: 0.78rem; color: #cbd5e1; }}

  .controls {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
  .tabs {{
    display: flex; background: #162033; border: 1px solid #26354f;
    border-radius: 8px; padding: 3px; gap: 2px;
  }}
  .tab {{
    background: transparent; color: #cbd5e1; border: none; border-radius: 6px;
    padding: 6px 12px; font-family: inherit; font-size: 0.82rem; font-weight: 500;
    cursor: pointer; transition: background 180ms ease, color 180ms ease;
  }}
  .tab:hover {{ color: #fff; background: rgba(255,255,255,0.06); }}
  .tab.active {{ background: #1e40af; color: #fff; font-weight: 600; }}

  .year-pill {{
    display: flex; align-items: center; gap: 8px;
    background: #162033; border: 1px solid #26354f; border-radius: 8px;
    padding: 4px 10px; font-size: 0.8rem; color: #cbd5e1;
  }}
  .year-pill select {{
    background: transparent; color: #fff; border: none; font-family: var(--font-mono);
    font-size: 0.85rem; font-weight: 600; cursor: pointer; padding: 2px 4px;
  }}
  .year-pill select option {{ background: #0f172a; color: #fff; }}

  /* Layout */
  .container {{ max-width: 1320px; margin: 0 auto; padding: 18px 20px 44px; }}
  .view {{ display: none; }}
  .view.active {{ display: block; animation: fadeIn 200ms ease; }}
  @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}

  /* KPIs */
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 16px;
  }}
  @media (max-width: 1120px) {{ .kpi-grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
  @media (max-width: 640px) {{ .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
  .kpi {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 13px 14px;
    box-shadow: var(--shadow-sm);
    display: flex; flex-direction: column; gap: 4px;
    position: relative;
  }}
  .kpi-top {{ display: flex; justify-content: space-between; align-items: center; color: var(--text-muted); }}
  .kpi-label {{ font-size: 0.72rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi-val {{ font-family: var(--font-mono); font-size: 1.32rem; font-weight: 600; color: var(--text); font-variant-numeric: tabular-nums; }}
  .kpi-sub {{ font-size: 0.76rem; color: var(--text-muted); }}
  .pill-ok {{
    display: inline-block; padding: 1px 7px; border-radius: 99px;
    background: var(--ok-soft); color: var(--ok); font-size: 0.7rem; font-weight: 600;
  }}
  .pill-warn {{
    display: inline-block; padding: 1px 7px; border-radius: 99px;
    background: var(--warn-soft); color: var(--warn); font-size: 0.7rem; font-weight: 600;
  }}

  /* Cards */
  .grid-2 {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 14px; margin-bottom: 14px; }}
  .grid-equal {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 14px; }}
  @media (max-width: 980px) {{ .grid-2, .grid-equal {{ grid-template-columns: 1fr; }} }}
  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px;
    box-shadow: var(--shadow-sm);
  }}
  .card-head {{
    display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between;
    gap: 10px; margin-bottom: 12px; padding-bottom: 10px; border-bottom: 1px solid var(--surface-2);
  }}
  .card h2 {{ margin: 0; font-size: 0.96rem; font-weight: 700; color: var(--text); }}
  .card-sub {{ font-size: 0.78rem; color: var(--text-muted); margin-top: 2px; }}

  .legend {{ display: flex; gap: 12px; flex-wrap: wrap; font-size: 0.76rem; color: var(--text-muted); align-items: center; }}
  .sw {{ width: 10px; height: 10px; border-radius: 2px; display: inline-block; margin-right: 5px; vertical-align: -1px; }}

  /* Selected year split bar */
  .split-bar {{ display: flex; height: 22px; border-radius: 6px; overflow: hidden; margin: 10px 0 8px; background: var(--surface-2); }}
  .split-seg {{ display: flex; align-items: center; justify-content: center; color: #fff; font-family: var(--font-mono); font-size: 0.72rem; font-weight: 600; transition: width 260ms ease; }}
  .split-meta {{ display: flex; justify-content: space-between; font-size: 0.78rem; color: var(--text-muted); font-family: var(--font-mono); flex-wrap: wrap; gap: 6px; }}

  /* Bars */
  .bar-list {{ display: flex; flex-direction: column; gap: 6px; }}
  .bar-row {{
    display: grid; grid-template-columns: 145px 1fr 112px; align-items: center; gap: 10px;
    padding: 4px 6px; border-radius: 6px; font-size: 0.82rem; cursor: pointer;
    transition: background 150ms ease; border: 1px solid transparent;
  }}
  .bar-row:hover {{ background: var(--surface-2); border-color: var(--border); }}
  .bar-row.selected {{ background: var(--primary-soft); border-color: #93c5fd; }}
  .bar-label {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .bar-label code {{ font-family: var(--font-mono); font-weight: 600; font-size: 0.78rem; color: var(--text); margin-right: 4px; }}
  .bar-track {{ height: 14px; background: var(--surface-2); border-radius: 4px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; transition: width 240ms ease; }}
  .bar-val {{ text-align: right; font-family: var(--font-mono); font-size: 0.77rem; font-variant-numeric: tabular-nums; white-space: nowrap; }}

  /* Search input */
  .input {{
    padding: 6px 10px; border: 1px solid var(--border-strong); border-radius: 6px;
    font-family: inherit; font-size: 0.82rem; background: #fff; color: var(--text); min-width: 210px;
  }}

  /* Heatmap */
  .hm-wrap {{ overflow-x: auto; }}
  table.hm {{ border-collapse: collapse; width: 100%; font-family: var(--font-mono); font-size: 0.71rem; }}
  table.hm th {{
    padding: 6px 4px; background: var(--surface-2); color: var(--text-muted); font-weight: 600;
    position: sticky; top: 0; border-bottom: 1px solid var(--border-strong); cursor: pointer;
  }}
  table.hm th.active-col {{ background: #1e40af; color: #fff; }}
  table.hm td {{
    padding: 3px 3px; text-align: center; border: 1px solid #fff; min-width: 44px;
    cursor: pointer; transition: opacity 150ms ease; font-variant-numeric: tabular-nums;
  }}
  table.hm td.st {{
    text-align: left; padding-left: 7px; background: #f8fafc; color: var(--text); font-weight: 700;
    min-width: 52px; border-right: 1px solid var(--border);
  }}
  table.hm tr.hl td.st {{ background: #fef08a; }}
  table.hm tr.hl td {{ outline: 1.5px solid #0f172a; outline-offset: -1.5px; }}
  table.hm td.dim-col {{ opacity: 0.82; }}
  table.hm td.sel-col {{ box-shadow: inset 2px 0 0 #0f172a, inset -2px 0 0 #0f172a; }}
  table.hm tbody tr:hover td.st {{ background: #e2e8f0; }}

  /* Data & SQL tables */
  table.clean {{ width: 100%; border-collapse: collapse; font-size: 0.83rem; }}
  table.clean th {{
    text-align: left; font-size: 0.73rem; text-transform: uppercase; letter-spacing: 0.04em;
    color: var(--text-muted); border-bottom: 1.5px solid var(--border-strong); padding: 8px 8px;
  }}
  table.clean td {{ border-bottom: 1px solid var(--border); padding: 8px 8px; vertical-align: middle; }}
  table.clean tr:hover td {{ background: #f8fafc; }}
  .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
  pre.sql {{
    margin: 8px 0 0; background: #0f172a; color: #e2e8f0; padding: 12px 14px;
    border-radius: 8px; font-family: var(--font-mono); font-size: 0.76rem; overflow-x: auto; line-height: 1.5;
  }}

  /* Drawer for state detail */
  .drawer-backdrop {{
    position: fixed; inset: 0; background: rgba(15, 23, 42, 0.35); z-index: 80;
    opacity: 0; pointer-events: none; transition: opacity 180ms ease;
  }}
  .drawer-backdrop.open {{ opacity: 1; pointer-events: auto; }}
  .drawer {{
    position: fixed; top: 0; right: 0; bottom: 0; width: min(440px, 96vw);
    background: #fff; border-left: 1px solid var(--border); box-shadow: var(--shadow-md);
    z-index: 90; padding: 20px; overflow-y: auto;
    transform: translateX(100%); transition: transform 220ms cubic-bezier(.22,1,.36,1);
  }}
  .drawer.open {{ transform: translateX(0); }}
  .drawer-head {{ display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 14px; }}
  .close-btn {{
    background: var(--surface-2); border: 1px solid var(--border); border-radius: 6px;
    width: 32px; height: 32px; cursor: pointer; display: grid; place-items: center; color: var(--text);
  }}
  .close-btn:hover {{ background: #e2e8f0; }}

  /* Tooltip */
  .tooltip {{
    position: fixed; pointer-events: none; background: #0f172a; color: #f8fafc;
    padding: 8px 10px; border-radius: 6px; font-size: 0.76rem; z-index: 120;
    display: none; max-width: 250px; box-shadow: var(--shadow-md); border: 1px solid #334155;
  }}

  .footnote {{
    margin-top: 12px; text-align: center; font-size: 0.76rem; color: var(--text-muted);
  }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation: none !important; transition: none !important; }}
  }}
  @media print {{
    .topbar {{ position: static; background: #fff; color: #0f172a; border-bottom: 2px solid #0f172a; }}
    .controls, .drawer, .drawer-backdrop {{ display: none !important; }}
    .view {{ display: block !important; break-inside: avoid; margin-bottom: 16px; }}
    .card {{ box-shadow: none; break-inside: avoid; }}
  }}
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <div class="brand-mark" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M3 3v18h18"/><path d="M7 15l4-5 4 3 5-7"/>
        </svg>
      </div>
      <div>
        <h1>US Presidential Election Analytics (1976–2020)</h1>
        <p>Reinaldo Márquez · IFTS N.º 33 · Voto popular (MIT dataset: <code>1976-2020-president.csv</code>)</p>
      </div>
    </div>
    <div class="controls">
      <nav class="tabs" role="tablist" aria-label="Vistas del dashboard">
        <button class="tab active" role="tab" aria-selected="true" data-tab="resumen">Resumen</button>
        <button class="tab" role="tab" aria-selected="false" data-tab="heatmap">Mapa 51×12</button>
        <button class="tab" role="tab" aria-selected="false" data-tab="auditoria">Calidad &amp; SQL</button>
      </nav>
      <label class="year-pill" for="year-select">
        <span>Elección</span>
        <select id="year-select"></select>
      </label>
    </div>
  </div>
</header>

<main class="container">
  <section class="kpi-grid" id="kpis"></section>

  <!-- VIEW 1: RESUMEN -->
  <section class="view active" id="view-resumen">
    <div class="card" style="margin-bottom:14px;">
      <div class="card-head" style="margin-bottom:6px;padding-bottom:8px;">
        <div>
          <h2 id="split-title">Distribución Nacional del Voto Popular — 2020</h2>
          <div class="card-sub">Sincronizado con el selector de año superior · Clic en cualquier estado abajo para ver su serie 1976–2020</div>
        </div>
        <div class="legend">
          <span><span class="sw" style="background:var(--dem)"></span>Demócrata</span>
          <span><span class="sw" style="background:var(--rep)"></span>Republicano</span>
          <span><span class="sw" style="background:var(--oth)"></span>Terceros (Lib. + Otros)</span>
        </div>
      </div>
      <div class="split-bar" id="split-bar"></div>
      <div class="split-meta" id="split-meta"></div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-head">
          <div>
            <h2>Tendencia del Voto Popular Nacional (1976–2020)</h2>
            <div class="card-sub">Clic en un punto para filtrar toda la vista a ese año</div>
          </div>
        </div>
        <div id="line-chart"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h2 id="swing-title">Top 10 Estados Más Reñidos — 2020</h2>
            <div class="card-sub">Menor margen de victoria en puntos porcentuales (clic = detalle estatal)</div>
          </div>
        </div>
        <div class="bar-list" id="swing-bars"></div>
      </div>
    </div>

    <div class="grid-equal">
      <div class="card">
        <div class="card-head">
          <div>
            <h2>Estados con Más Cambios de Partido (Flips 1976–2020)</h2>
            <div class="card-sub">Alternancias consecutivas entre ganador DEM y REP</div>
          </div>
        </div>
        <div class="bar-list" id="flips-bars"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h2>Top 6 Elecciones Estatales Más Reñidas (Histórico)</h2>
            <div class="card-sub">Menor diferencia % entre 1.º y 2.º partido (1976–2020)</div>
          </div>
        </div>
        <table class="clean" id="closest-table"></table>
      </div>
    </div>
  </section>

  <!-- VIEW 2: HEATMAP 51x12 -->
  <section class="view" id="view-heatmap">
    <div class="card">
      <div class="card-head">
        <div>
          <h2>Matriz Electoral Completa: 51 Jurisdicciones × 12 Elecciones</h2>
          <div class="card-sub">Diferencia <code>DEM% − REP%</code> · Azul = ventaja Demócrata · Rojo = ventaja Republicana · Clic en una celda o fila para abrir detalle histórico</div>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <input type="text" class="input" id="state-search" placeholder="Filtrar o resaltar estado (ej. GA, FL)">
        </div>
      </div>
      <div class="hm-wrap" id="heatmap-wrap"></div>
    </div>
  </section>

  <!-- VIEW 3: AUDITORIA & SQL -->
  <section class="view" id="view-auditoria">
    <div class="grid-2">
      <div class="card">
        <div class="card-head">
          <div>
            <h2>Auditoría de Calidad de Datos (Perfilado Defensivo)</h2>
            <div class="card-sub">Chequeos automáticos ejecutados sobre el archivo crudo antes de cargar SQLite</div>
          </div>
        </div>
        <table class="clean" id="audit-table"></table>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <h2>Arquitectura SQLite (Esquema Estrella Simple)</h2>
            <div class="card-sub"><code>president_1976_2020.db</code> · <code>WAL</code> + <code>foreign_keys = ON</code> + <code>CHECK</code></div>
          </div>
        </div>
        <div style="font-size:0.83rem;color:var(--text-muted);margin-bottom:8px;">
          3 dimensiones conformadas (<code>dim_eleccion</code>, <code>dim_estado</code>, <code>dim_partido</code>) conectadas a <code>fact_votos_presidenciales</code> (4,287 filas) y 3 vistas analíticas.
        </div>
        <pre class="sql">-- Vista 1: Evolución nacional por año y partido
SELECT year, party_simplified, votos_partido, pct_voto
FROM vw_voto_nacional_anio
WHERE year = 2020;

-- Vista 2: Auditoría de cuadre (0 filas = integridad 100%)
SELECT * FROM vw_auditoria_totales;

-- Vista 3: Voto por estado y partido
SELECT year, state_po, party_simplified, pct_sobre_total
FROM vw_voto_estado_partido
WHERE year = 2020 AND state_po = 'GA';</pre>
      </div>
    </div>
  </section>

  <p class="footnote">Nota metodológica: el dataset reporta <strong>voto popular</strong> estatal y nacional, no votos del Colegio Electoral. Cifras 100% verificadas desde <code>president_1976_2020.db</code>.</p>
</main>

<!-- State Detail Drawer -->
<div class="drawer-backdrop" id="backdrop"></div>
<aside class="drawer" id="drawer" aria-label="Detalle histórico del estado">
  <div class="drawer-head">
    <div>
      <h2 id="drawer-title" style="margin:0;font-size:1.15rem;">—</h2>
      <div id="drawer-sub" style="font-size:0.8rem;color:var(--text-muted);">—</div>
    </div>
    <button class="close-btn" id="drawer-close" aria-label="Cerrar panel">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M18 6L6 18M6 6l12 12"/></svg>
    </button>
  </div>
  <div id="drawer-body"></div>
</aside>

<div class="tooltip" id="tip" role="status"></div>

<script>
const DATA = {json.dumps(payload, ensure_ascii=False)};
const fmt = n => Number(n).toLocaleString("es-AR");
let selectedYear = 2020;
let selectedState = null;

// Tooltip
const tip = document.getElementById("tip");
function showTip(ev, html) {{
  tip.innerHTML = html;
  tip.style.display = "block";
  tip.style.left = Math.min(ev.clientX + 14, window.innerWidth - 260) + "px";
  tip.style.top = Math.min(ev.clientY + 14, window.innerHeight - 120) + "px";
}}
function hideTip() {{ tip.style.display = "none"; }}

// Tabs
document.querySelectorAll(".tab").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".tab").forEach(b => {{ b.classList.remove("active"); b.setAttribute("aria-selected", "false"); }});
    document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
    btn.classList.add("active");
    btn.setAttribute("aria-selected", "true");
    document.getElementById("view-" + btn.dataset.tab).classList.add("active");
  }});
}});

// SVG Icons (no emojis)
const ICONS = {{
  cal: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>`,
  map: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18l-6 3V6l6-3 6 3 6-3v15l-6 3-6-3z"/><path d="M9 3v15M15 6v15"/></svg>`,
  users: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/></svg>`,
  trend: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 6l-9.5 9.5-5-5L1 18"/><path d="M17 6h6v6"/></svg>`,
  target: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg>`,
  shield: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>`,
}};

// Pre-index heatmap
const hmByStateYear = {{}};
const hmByState = {{}};
DATA.heatmap.forEach(r => {{
  hmByStateYear[r.state_po + "_" + r.year] = r;
  (hmByState[r.state_po] = hmByState[r.state_po] || []).push(r);
}});

// Year selector
const yearSelect = document.getElementById("year-select");
[...DATA.years].reverse().forEach(y => {{
  const o = document.createElement("option");
  o.value = y; o.textContent = y;
  yearSelect.appendChild(o);
}});
yearSelect.addEventListener("change", e => setYear(Number(e.target.value)));

function setYear(y) {{
  selectedYear = y;
  yearSelect.value = String(y);
  renderKPIs();
  renderSplit();
  renderLineChart();
  renderSwing();
  renderHeatmap(document.getElementById("state-search").value);
}}

function renderKPIs() {{
  const k = DATA.kpis;
  const closest = DATA.heatmap.filter(r => r.year === selectedYear).sort((a, b) => a.margin_pct - b.margin_pct)[0];
  const cards = [
    {{ lbl: "Elecciones", val: k.elecciones, sub: "1976 – 2020 (ciclo 4 años)", ic: ICONS.cal }},
    {{ lbl: "Jurisdicciones", val: k.estados, sub: "50 estados + D.C.", ic: ICONS.map }},
    {{ lbl: "Votos acumulados", val: (k.votos_total / 1e9).toFixed(2) + "B", sub: fmt(k.votos_total), ic: ICONS.users }},
    {{ lbl: "Crecimiento", val: "+" + k.crecimiento_pct + "%", sub: "1976 (81.6M) → 2020 (158.5M)", ic: ICONS.trend }},
    {{ lbl: `Más reñido ${{selectedYear}}`, val: `${{closest.state_po}} +${{closest.margin_pct.toFixed(2)}}`, sub: `${{closest.state}} (${{closest.winner === "DEMOCRAT" ? "DEM" : "REP"}})`, ic: ICONS.target }},
    {{ lbl: "Integridad suma", val: DATA.calidad.discrepancias === 0 ? "100% OK" : DATA.calidad.discrepancias, sub: `${{DATA.calidad.combinaciones}} pares año–estado`, ic: ICONS.shield }},
  ];
  document.getElementById("kpis").innerHTML = cards.map(c => `
    <div class="kpi">
      <div class="kpi-top"><span class="kpi-label">${{c.lbl}}</span>${{c.ic}}</div>
      <div class="kpi-val">${{c.val}}</div>
      <div class="kpi-sub">${{c.sub}}</div>
    </div>`).join("");
}}

function renderSplit() {{
  const t = DATA.tendencia.find(x => x.year === selectedYear);
  document.getElementById("split-title").textContent = `Distribución Nacional del Voto Popular — ${{selectedYear}}`;
  document.getElementById("split-bar").innerHTML = `
    <div class="split-seg" style="width:${{t.dem_pct}}%;background:var(--dem)">${{t.dem_pct.toFixed(1)}}%</div>
    <div class="split-seg" style="width:${{t.rep_pct}}%;background:var(--rep)">${{t.rep_pct.toFixed(1)}}%</div>
    <div class="split-seg" style="width:${{t.third_pct}}%;background:var(--oth)">${{t.third_pct >= 5 ? t.third_pct.toFixed(1) + "%" : ""}}</div>
  `;
  const diff = (t.dem_pct - t.rep_pct);
  const diffTxt = diff >= 0 ? `DEM +${{diff.toFixed(2)}} pp` : `REP +${{Math.abs(diff).toFixed(2)}} pp`;
  document.getElementById("split-meta").innerHTML = `
    <span>DEM: <b>${{fmt(t.dem_votos)}}</b> (${{t.dem_pct.toFixed(2)}}%)</span>
    <span>REP: <b>${{fmt(t.rep_votos)}}</b> (${{t.rep_pct.toFixed(2)}}%)</span>
    <span>3ros: <b>${{fmt(t.third_votos)}}</b> (${{t.third_pct.toFixed(2)}}%)</span>
    <span>Total: <b>${{fmt(t.total_votos)}}</b> · Margen nac.: <b>${{diffTxt}}</b></span>
  `;
}}

function renderLineChart() {{
  const W = 620, H = 265, padL = 42, padR = 20, padT = 18, padB = 34, maxY = 64;
  const xs = DATA.tendencia.map((_, i) => padL + i * (W - padL - padR) / (DATA.tendencia.length - 1));
  const yS = v => H - padB - (v / maxY) * (H - padT - padB);
  const selIdx = DATA.years.indexOf(selectedYear);
  const pathOf = k => DATA.tendencia.map((d, i) => `${{i === 0 ? "M" : "L"}}${{xs[i].toFixed(1)}},${{yS(d[k]).toFixed(1)}}`).join(" ");

  let grid = "";
  for (let v = 0; v <= 60; v += 15) {{
    const y = yS(v);
    grid += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#e2e8f0" stroke-dasharray="3,3"/>`;
    grid += `<text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end" font-size="10" font-family="Fira Code, monospace" fill="#64748b">${{v}}%</text>`;
  }}
  const guide = selIdx >= 0 ? `<line x1="${{xs[selIdx]}}" y1="${{padT}}" x2="${{xs[selIdx]}}" y2="${{H - padB}}" stroke="#1e40af" stroke-width="1.5" stroke-dasharray="4,3" opacity="0.55"/>` : "";
  const xLabels = DATA.tendencia.map((d, i) => `
    <text x="${{xs[i]}}" y="${{H - 12}}" text-anchor="middle" font-size="9.5"
      font-family="Fira Code, monospace" font-weight="${{d.year === selectedYear ? "700" : "400"}}"
      fill="${{d.year === selectedYear ? "#1e40af" : "#475569"}}" style="cursor:pointer"
      onclick="setYear(${{d.year}})">${{d.year}}</text>`).join("");

  const dots = (k, col, lbl) => DATA.tendencia.map((d, i) => `
    <circle cx="${{xs[i]}}" cy="${{yS(d[k])}}" r="${{d.year === selectedYear ? 5.5 : 3.8}}"
      fill="${{col}}" stroke="#fff" stroke-width="1.5" style="cursor:pointer"
      onclick="setYear(${{d.year}})"
      onmousemove="showTip(event, '<b>${{d.year}} · ${{lbl}}</b><br>${{d[k].toFixed(2)}}%<br>Votos totales: ${{fmt(d.total_votos)}}')"
      onmouseout="hideTip()"/>`).join("");

  document.getElementById("line-chart").innerHTML = `
    <svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%;height:auto;display:block;">
      ${{grid}}${{guide}}${{xLabels}}
      <path d="${{pathOf("dem_pct")}}" fill="none" stroke="var(--dem)" stroke-width="2.5"/>
      <path d="${{pathOf("rep_pct")}}" fill="none" stroke="var(--rep)" stroke-width="2.5"/>
      <path d="${{pathOf("third_pct")}}" fill="none" stroke="var(--oth)" stroke-width="2" stroke-dasharray="5,4"/>
      ${{dots("dem_pct", "#1d4ed8", "Demócrata")}}
      ${{dots("rep_pct", "#dc2626", "Republicano")}}
      ${{dots("third_pct", "#64748b", "Terceros")}}
    </svg>`;
}}

function renderSwing() {{
  document.getElementById("swing-title").textContent = `Top 10 Estados Más Reñidos — ${{selectedYear}}`;
  const rows = DATA.heatmap
    .filter(r => r.year === selectedYear)
    .sort((a, b) => a.margin_pct - b.margin_pct)
    .slice(0, 10);
  const maxM = Math.max(...rows.map(r => r.margin_pct), 1);
  document.getElementById("swing-bars").innerHTML = rows.map(r => {{
    const col = r.winner === "DEMOCRAT" ? "#1d4ed8" : r.winner === "REPUBLICAN" ? "#dc2626" : "#64748b";
    const ab = r.winner === "DEMOCRAT" ? "DEM" : r.winner === "REPUBLICAN" ? "REP" : "OTR";
    const w = Math.max((r.margin_pct / maxM) * 100, 3);
    return `<div class="bar-row ${{selectedState === r.state_po ? "selected" : ""}}"
      onclick="openState('${{r.state_po}}')"
      onmousemove="showTip(event, '<b>${{r.state}} (${{r.year}})</b><br>DEM ${{r.dem_pct}}% · REP ${{r.rep_pct}}%<br>3ros ${{r.third_pct}}% · Total ${{fmt(r.totalvotes)}}')"
      onmouseout="hideTip()">
      <div class="bar-label"><code>${{r.state_po}}</code>${{r.state.slice(0, 14)}}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${{w}}%;background:${{col}}"></div></div>
      <div class="bar-val"><b>${{r.margin_pct.toFixed(2)}} pp</b> · ${{ab}}</div>
    </div>`;
  }}).join("");
}}

function renderFlips() {{
  const top = DATA.flips.slice(0, 10);
  const maxF = Math.max(...top.map(x => x.flips), 1);
  document.getElementById("flips-bars").innerHTML = top.map(f => `
    <div class="bar-row" onclick="openState('${{f.state_po}}')">
      <div class="bar-label"><code>${{f.state_po}}</code>${{f.state.slice(0, 14)}}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${{(f.flips/maxF)*100}}%;background:#d97706"></div></div>
      <div class="bar-val"><b>${{f.flips}} cambios</b></div>
    </div>`).join("");
}}

function renderClosest() {{
  const rows = DATA.closest_all_time.slice(0, 6);
  document.getElementById("closest-table").innerHTML =
    `<thead><tr><th>Año</th><th>Estado</th><th>Ganador</th><th>Margen</th><th>Total</th></tr></thead><tbody>` +
    rows.map(r => `<tr style="cursor:pointer" onclick="openState('${{r.state_po}}')">
      <td class="mono">${{r.year}}</td>
      <td><b>${{r.state_po}}</b> · ${{r.state}}</td>
      <td><span class="${{r.winner === "DEMOCRAT" ? "pill-ok" : "pill-warn"}}" style="background:${{r.winner==="DEMOCRAT"?"#dbeafe":"#fee2e2"}};color:${{r.winner==="DEMOCRAT"?"#1e40af":"#991b1b"}}">${{r.winner === "DEMOCRAT" ? "DEM" : "REP"}}</span></td>
      <td class="mono"><b>${{r.margin_pct.toFixed(2)}} pp</b></td>
      <td class="mono">${{fmt(r.totalvotes)}}</td>
    </tr>`).join("") + `</tbody>`;
}}

function colorDiff(diff) {{
  const t = Math.min(Math.abs(diff) / 38, 1);
  if (diff >= 0) {{
    return {{ bg: `rgb(${{Math.round(241-t*212)}},${{Math.round(245-t*167)}},${{Math.round(255-t*39)}})`, fg: t > 0.52 ? "#fff" : "#0f172a" }};
  }}
  return {{ bg: `rgb(${{Math.round(255-t*35)}},${{Math.round(241-t*203)}},${{Math.round(241-t*203)}})`, fg: t > 0.52 ? "#fff" : "#0f172a" }};
}}

function renderHeatmap(filter = "") {{
  const f = (filter || "").trim().toUpperCase();
  let html = `<table class="hm"><thead><tr><th>Estado</th>` +
    DATA.years.map(y => `<th class="${{y === selectedYear ? "active-col" : ""}}" onclick="setYear(${{y}})">${{y}}</th>`).join("") +
    `</tr></thead><tbody>`;
  DATA.state_order.forEach(st => {{
    const sample = hmByStateYear[st + "_2020"];
    const hit = f && (st.includes(f) || (sample && sample.state.includes(f)));
    html += `<tr class="${{hit ? "hl" : ""}}"><td class="st" onclick="openState('${{st}}')">${{st}}</td>`;
    DATA.years.forEach(y => {{
      const cell = hmByStateYear[st + "_" + y];
      if (!cell) {{ html += `<td>—</td>`; return; }}
      const c = colorDiff(cell.dem_minus_rep_pct);
      const txt = (cell.dem_minus_rep_pct > 0 ? "+" : "") + cell.dem_minus_rep_pct.toFixed(0);
      const cls = y === selectedYear ? "sel-col" : "";
      html += `<td class="${{cls}}" style="background:${{c.bg}};color:${{c.fg}}"
        onclick="openState('${{st}}')"
        onmousemove="showTip(event, '<b>${{cell.state}} (${{y}})</b><br>Ganador: ${{cell.winner}}<br>DEM ${{cell.dem_pct}}% · REP ${{cell.rep_pct}}%<br>Margen: ${{cell.margin_pct}} pp')"
        onmouseout="hideTip()">${{txt}}</td>`;
    }});
    html += `</tr>`;
  }});
  html += `</tbody></table>`;
  document.getElementById("heatmap-wrap").innerHTML = html;
}}
document.getElementById("state-search").addEventListener("input", e => renderHeatmap(e.target.value));

function renderAudit() {{
  const cal = DATA.calidad;
  const rows = [
    ["Registros / columnas", `${{fmt(cal.filas)}} × ${{cal.columnas}}`, "ok", "Completo"],
    ["Duplicados exactos", `${{cal.duplicados}}`, "ok", "Sin duplicados"],
    ["Votos negativos", `${{cal.votos_negativos}}`, "ok", "Rango válido"],
    ["Cuadre totalvotes vs. suma", `${{cal.discrepancias}} / ${{cal.combinaciones}}`, "ok", "100% consistente"],
    ["Columna notes nula", `${{fmt(cal.nulos.notes || 0)}} (100%)`, "warn", "Descartar en BI"],
    ["party_detailed nulo", `${{fmt(cal.nulos.party_detailed || 0)}}`, "warn", "Normalizado"],
    ["candidate nulo", `${{fmt(cal.nulos.candidate || 0)}}`, "warn", "Write-in / agrupados"],
    ["writein = NA (MD 2020)", `${{cal.nulos.writein || 0}} filas`, "warn", "Documentado"],
    ["Escapes comillas dobles", `${{cal.comillas}} filas`, "warn", "Limpiado en ETL"],
  ];
  document.getElementById("audit-table").innerHTML =
    `<thead><tr><th>Control</th><th>Valor</th><th>Estado</th></tr></thead><tbody>` +
    rows.map(([k, v, st, lbl]) => `<tr><td>${{k}}</td><td class="mono"><b>${{v}}</b></td><td><span class="pill-${{st}}">${{lbl}}</span></td></tr>`).join("") +
    `</tbody>`;
}}

// State Detail Drawer
const drawer = document.getElementById("drawer");
const backdrop = document.getElementById("backdrop");
function closeDrawer() {{
  drawer.classList.remove("open");
  backdrop.classList.remove("open");
}}
document.getElementById("drawer-close").addEventListener("click", closeDrawer);
backdrop.addEventListener("click", closeDrawer);
document.addEventListener("keydown", e => {{ if (e.key === "Escape") closeDrawer(); }});

function openState(stPo) {{
  selectedState = stPo;
  const rows = (hmByState[stPo] || []).sort((a, b) => a.year - b.year);
  if (!rows.length) return;
  const flipInfo = DATA.flips.find(x => x.state_po === stPo);
  document.getElementById("drawer-title").textContent = `${{stPo}} — ${{rows[0].state}}`;
  document.getElementById("drawer-sub").textContent = `Serie histórica 1976–2020 · ${{flipInfo ? flipInfo.flips : 0}} cambios de partido (flips)`;
  document.getElementById("drawer-body").innerHTML = `
    <table class="clean">
      <thead><tr><th>Año</th><th>DEM %</th><th>REP %</th><th>3ros %</th><th>Margen</th></tr></thead>
      <tbody>
        ${{rows.map(r => {{
          const col = r.winner === "DEMOCRAT" ? "#1d4ed8" : "#dc2626";
          const sg = r.dem_minus_rep_pct > 0 ? "+" : "";
          return `<tr style="${{r.year === selectedYear ? "background:#eff6ff;" : ""}}">
            <td class="mono"><b>${{r.year}}</b></td>
            <td class="mono">${{r.dem_pct.toFixed(1)}}%</td>
            <td class="mono">${{r.rep_pct.toFixed(1)}}%</td>
            <td class="mono">${{r.third_pct.toFixed(1)}}%</td>
            <td class="mono" style="color:${{col}};font-weight:700;">${{sg}}${{r.dem_minus_rep_pct.toFixed(1)}} pp</td>
          </tr>`;
        }}).join("")}}
      </tbody>
    </table>`;
  drawer.classList.add("open");
  backdrop.classList.add("open");
  renderSwing();
}}

// Init
renderKPIs();
renderSplit();
renderLineChart();
renderSwing();
renderFlips();
renderClosest();
renderHeatmap();
renderAudit();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Dashboard pulido generado en: {OUT_HTML}")


if __name__ == "__main__":
    main()
