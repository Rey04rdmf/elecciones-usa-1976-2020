import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "1976-2020-president.csv"
JSON_PATH = BASE_DIR / "resumen_president.json"
GRAFICOS_DIR = BASE_DIR / "graficos"
GRAFICOS_DIR.mkdir(exist_ok=True)
HTML_PATH = BASE_DIR / "dashboard_elecciones_usa.html"

COLOR_DEM = "#2563EB"
COLOR_REP = "#DC2626"
COLOR_OTH = "#6B7280"
BG_LIGHT = "#F8FAFC"


def inspect_anomalies():
    print("=== Inspección rápida de writein nulos ===")
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), 2):
            if r["writein"].strip().upper() not in ("TRUE", "FALSE"):
                print(
                    f"  Línea {line_no}: {r['year']} {r['state_po']} | "
                    f"candidate={r['candidate']!r} | writein={r['writein']!r} | "
                    f"votes={r['candidatevotes']} | party={r['party_simplified']}"
                )


def make_static_charts(data: dict):
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.spines.top"] = False
    plt.rcParams["axes.spines.right"] = False

    # --- Gráfico 1: Evolución % voto popular nacional ---
    trend = data["tendencia_nacional"]
    years = [t["year"] for t in trend]
    dem = [t["dem_pct"] for t in trend]
    rep = [t["rep_pct"] for t in trend]
    oth = [t["third_pct"] for t in trend]

    fig, ax = plt.subplots(figsize=(10, 5), facecolor="white")
    ax.set_facecolor(BG_LIGHT)
    ax.plot(years, dem, marker="o", linewidth=2.5, color=COLOR_DEM, label="Demócrata")
    ax.plot(years, rep, marker="o", linewidth=2.5, color=COLOR_REP, label="Republicano")
    ax.plot(years, oth, marker="s", linewidth=2.0, linestyle="--", color=COLOR_OTH, label="Terceros partidos (Lib. + Otros)")

    # Etiqueta pico terceros partidos
    peak = max(trend, key=lambda x: x["third_pct"])
    ax.annotate(
        f"Pico terceros\n{peak['year']}: {peak['third_pct']:.1f}%",
        xy=(peak["year"], peak["third_pct"]),
        xytext=(peak["year"] + 2.2, peak["third_pct"] + 4.5),
        fontsize=8.5,
        color="#374151",
        arrowprops=dict(arrowstyle="->", color="#6B7280", lw=1.0),
    )

    # Etiquetas 2020
    ax.annotate(f"{dem[-1]:.1f}%", (years[-1], dem[-1]), xytext=(6, 4), textcoords="offset points", color=COLOR_DEM, fontsize=8.5, fontweight="bold")
    ax.annotate(f"{rep[-1]:.1f}%", (years[-1], rep[-1]), xytext=(6, -10), textcoords="offset points", color=COLOR_REP, fontsize=8.5, fontweight="bold")

    ax.set_title("Evolución del Voto Popular Presidencial en EE. UU. (1976–2020)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("% del Voto Popular Total", fontsize=10)
    ax.set_xticks(years)
    ax.set_ylim(0, 65)
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", loc="upper right")
    fig.tight_layout()
    fig.savefig(GRAFICOS_DIR / "01_evolucion_voto_nacional.png", dpi=150)
    plt.close(fig)

    # --- Gráfico 2: Top 12 estados más competitivos (2020) ---
    swing = list(reversed(data["swing_2020_top12"]))
    labels = [f"{s['state_po']} — {s['state'].title()}" for s in swing]
    margins = [s["margin_pct"] for s in swing]
    colors = [COLOR_DEM if s["winner"] == "DEMOCRAT" else COLOR_REP for s in swing]

    fig, ax = plt.subplots(figsize=(9.5, 5.5), facecolor="white")
    ax.set_facecolor(BG_LIGHT)
    bars = ax.barh(labels, margins, color=colors, alpha=0.9, height=0.68)
    for bar, s in zip(bars, swing):
        ax.text(
            bar.get_width() + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{s['margin_pct']:.2f} pp ({'DEM' if s['winner'] == 'DEMOCRAT' else 'REP'})",
            va="center",
            fontsize=8.5,
            color="#1F2937",
            fontweight="bold",
        )
    ax.set_xlim(0, max(margins) + 2.6)
    ax.set_title("Top 12 Estados Más Competitivos (Swing States) — Elección 2020", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Margen de victoria (puntos porcentuales)", fontsize=10)
    ax.grid(axis="x", linestyle=":", alpha=0.6)
    fig.tight_layout()
    fig.savefig(GRAFICOS_DIR / "02_swing_states_2020.png", dpi=150)
    plt.close(fig)

    # --- Gráfico 3: Heatmap 51 jurisdicciones x 12 elecciones (DEM% - REP%) ---
    hm = pd.DataFrame(data["heatmap"])
    piv = hm.pivot(index="state_po", columns="year", values="dem_minus_rep_pct")
    # Ordenar estados desde más demócrata a más republicano (promedio histórico)
    order = piv.mean(axis=1).sort_values(ascending=False).index
    piv = piv.loc[order]

    fig, ax = plt.subplots(figsize=(11, 12.5), facecolor="white")
    # Escala divergente centrada en 0 (rojo = ventaja REP, azul = ventaja DEM)
    im = ax.imshow(piv.values, cmap="RdBu", aspect="auto", vmin=-40, vmax=40)
    ax.set_xticks(range(len(piv.columns)))
    ax.set_xticklabels(piv.columns, fontsize=9, fontweight="bold")
    ax.set_yticks(range(len(piv.index)))
    ax.set_yticklabels(piv.index, fontsize=8)
    ax.set_title("Mapa de Calor Electoral: Ventaja DEM − REP por Estado y Año (1976–2020)", fontsize=12.5, fontweight="bold", pad=14)
    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cbar.set_label("Margen DEM% − REP% (Azul: Demócrata | Rojo: Republicano)", fontsize=9)
    fig.tight_layout()
    fig.savefig(GRAFICOS_DIR / "03_heatmap_estados_1976_2020.png", dpi=150)
    plt.close(fig)

    print(f"Gráficos PNG guardados en: {GRAFICOS_DIR}")


def build_interactive_html(data: dict):
    # Precomputar orden de estados por promedio DEM-REP
    by_state = {}
    for row in data["heatmap"]:
        by_state.setdefault(row["state_po"], []).append(row["dem_minus_rep_pct"])
    state_order = sorted(by_state.keys(), key=lambda s: sum(by_state[s]) / len(by_state[s]), reverse=True)

    payload = {
        "years": data["anios"],
        "state_order": state_order,
        "tendencia": data["tendencia_nacional"],
        "heatmap": data["heatmap"],
        "flips": data["flips_por_estado"][:10],
        "calidad": {
            "filas": data["filas"],
            "duplicados": data["duplicados_exactos"],
            "discrepancias": data["discrepancias_totalvotes_vs_suma"],
            "combinaciones": data["combinaciones_anio_estado"],
            "nulos": data["nulos_por_columna"],
            "comillas": data["anomalias_comillas_dobles"],
            "writein_true": data["registros_writein_true"],
        },
        "kpis": {
            "elecciones": data["num_anios"],
            "estados": data["num_estados_incluido_dc"],
            "votos_total": data["votos_totales_1976_2020"],
            "votos_1976": data["votos_1976"],
            "votos_2020": data["votos_2020"],
            "crecimiento_pct": data["crecimiento_votos_1976_2020_pct"],
            "swing_top": data["swing_2020_top12"][0],
        },
    }

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dashboard Electoral EE. UU. (1976–2020) — Ejercicio CV Reinaldo Márquez</title>
<style>
  :root {{
    --bg: #f1f5f9;
    --card: #ffffff;
    --text: #0f172a;
    --muted: #475569;
    --border: #e2e8f0;
    --dem: #2563eb;
    --rep: #dc2626;
    --oth: #64748b;
    --ok: #16a34a;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }}
  header {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    color: white;
    padding: 22px 28px;
  }}
  header h1 {{ margin: 0 0 4px 0; font-size: 1.35rem; }}
  header p {{ margin: 0; font-size: 0.9rem; opacity: 0.88; }}
  main {{ max-width: 1180px; margin: 20px auto; padding: 0 16px 36px; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
  }}
  .kpi {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 16px;
  }}
  .kpi .label {{ font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
  .kpi .value {{ font-size: 1.45rem; font-weight: 700; margin-top: 4px; }}
  .kpi .sub {{ font-size: 0.8rem; color: var(--muted); margin-top: 2px; }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px 20px;
    margin-bottom: 16px;
  }}
  .card-head {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 12px;
  }}
  .card h2 {{ margin: 0; font-size: 1.05rem; }}
  .card .hint {{ font-size: 0.82rem; color: var(--muted); }}
  .two-col {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 16px; }}
  @media (max-width: 900px) {{ .two-col {{ grid-template-columns: 1fr; }} }}
  select, input[type="text"] {{
    padding: 6px 10px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    font-size: 0.88rem;
    background: white;
  }}
  .legend {{ display: flex; gap: 14px; font-size: 0.82rem; color: var(--muted); flex-wrap: wrap; }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; margin-right: 5px; }}
  .bar-row {{
    display: grid;
    grid-template-columns: 135px 1fr 125px;
    align-items: center;
    gap: 8px;
    margin-bottom: 7px;
    font-size: 0.84rem;
  }}
  .bar-track {{ background: #e2e8f0; border-radius: 4px; height: 16px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 4px; }}
  .heatmap-wrap {{ overflow-x: auto; }}
  table.hm {{ border-collapse: collapse; width: 100%; font-size: 0.72rem; }}
  table.hm th {{ padding: 4px 3px; background: #f8fafc; color: var(--muted); position: sticky; top: 0; }}
  table.hm td {{
    padding: 2px 3px;
    text-align: center;
    border: 1px solid #ffffff;
    min-width: 44px;
    cursor: default;
  }}
  table.hm td.st {{
    font-weight: 700;
    background: #f8fafc;
    color: var(--text);
    text-align: left;
    padding-left: 6px;
    min-width: 46px;
  }}
  table.hm tr.hl td.st {{ background: #fef08a; }}
  table.hm tr.hl td {{ outline: 2px solid #0f172a; outline-offset: -2px; }}
  .tooltip {{
    position: fixed;
    pointer-events: none;
    background: #0f172a;
    color: white;
    padding: 8px 10px;
    border-radius: 6px;
    font-size: 0.78rem;
    z-index: 999;
    display: none;
    max-width: 240px;
    box-shadow: 0 6px 18px rgba(0,0,0,0.2);
  }}
  .audit-table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; }}
  .audit-table th, .audit-table td {{ border-bottom: 1px solid var(--border); padding: 7px 6px; text-align: left; }}
  .badge-ok {{ background: #dcfce7; color: #166534; padding: 2px 8px; border-radius: 99px; font-size: 0.75rem; font-weight: 600; }}
  .badge-warn {{ background: #fef3c7; color: #92400e; padding: 2px 8px; border-radius: 99px; font-size: 0.75rem; font-weight: 600; }}
  footer {{ text-align: center; color: var(--muted); font-size: 0.78rem; margin-top: 8px; }}
</style>
</head>
<body>
<header>
  <h1>Resultados Presidenciales EE. UU. (1976–2020) — Dashboard Ejecutivo</h1>
  <p>Ejercicio práctico de análisis y visualización de datos (Proyecto 1 · CV Reinaldo Márquez) · Fuente: 1976-2020-president.csv · 100% offline</p>
</header>

<main>
  <section class="kpi-grid" id="kpis"></section>

  <section class="two-col">
    <div class="card">
      <div class="card-head">
        <div>
          <h2>1. Evolución del voto popular nacional</h2>
          <div class="hint">% sobre total de votos válidos por elección (1976–2020)</div>
        </div>
        <div class="legend">
          <span><span class="dot" style="background:var(--dem)"></span>Demócrata</span>
          <span><span class="dot" style="background:var(--rep)"></span>Republicano</span>
          <span><span class="dot" style="background:var(--oth)"></span>3ros partidos</span>
        </div>
      </div>
      <div id="line-chart"></div>
    </div>

    <div class="card">
      <div class="card-head">
        <div>
          <h2>2. Estados más reñidos (Swing States)</h2>
          <div class="hint">Menor margen de victoria en puntos porcentuales</div>
        </div>
        <label style="font-size:0.84rem;color:var(--muted);">
          Año:
          <select id="year-select"></select>
        </label>
      </div>
      <div id="swing-bars"></div>
    </div>
  </section>

  <section class="card">
    <div class="card-head">
      <div>
        <h2>3. Mapa de calor: 51 jurisdicciones × 12 elecciones (DEM% − REP%)</h2>
        <div class="hint">Azul = ventaja Demócrata · Rojo = ventaja Republicana · Ordenado de mayor promedio DEM a mayor promedio REP</div>
      </div>
      <input type="text" id="state-search" placeholder="Resaltar estado (ej. FL, GA, OH)">
    </div>
    <div class="heatmap-wrap" id="heatmap"></div>
  </section>

  <section class="two-col">
    <div class="card">
      <h2>4. Estados con más cambios de partido (Flips 1976–2020)</h2>
      <div id="flips-list" style="margin-top:10px;"></div>
    </div>

    <div class="card">
      <h2>5. Auditoría de calidad de datos (Perfilado)</h2>
      <table class="audit-table" id="audit-table" style="margin-top:8px;"></table>
    </div>
  </section>

  <footer>Generado a partir de datos reales verificados (<code>president_1976_2020.db</code> + <code>resumen_president.json</code>).</footer>
</main>

<div class="tooltip" id="tip"></div>

<script>
const DATA = {json.dumps(payload, ensure_ascii=False)};

const fmt = n => n.toLocaleString("es-AR");
const tip = document.getElementById("tip");
function showTip(ev, html) {{
  tip.innerHTML = html;
  tip.style.display = "block";
  const x = Math.min(ev.clientX + 12, window.innerWidth - 255);
  const y = Math.min(ev.clientY + 12, window.innerHeight - 110);
  tip.style.left = x + "px";
  tip.style.top = y + "px";
}}
function hideTip() {{ tip.style.display = "none"; }}

// KPIs
const k = DATA.kpis;
const kpiCards = [
  {{ label: "Elecciones cubiertas", value: k.elecciones, sub: "1976 a 2020 (ciclo cada 4 años)" }},
  {{ label: "Jurisdicciones", value: k.estados, sub: "50 estados + DC" }},
  {{ label: "Voto popular acumulado", value: (k.votos_total / 1e9).toFixed(2) + "B", sub: `${{fmt(k.votos_total)}} votos` }},
  {{ label: "Crecimiento 1976→2020", value: "+" + k.crecimiento_pct + "%", sub: `${{(k.votos_1976/1e6).toFixed(1)}}M → ${{(k.votos_2020/1e6).toFixed(1)}}M` }},
  {{ label: "Más reñido en 2020", value: `${{k.swing_top.state_po}} (+${{k.swing_top.margin_pct}} pp)`, sub: `${{k.swing_top.state}} (${{k.swing_top.winner}})` }},
  {{ label: "Cuadre de totales", value: DATA.calidad.discrepancias === 0 ? "100% OK" : DATA.calidad.discrepancias + " dif.", sub: `${{DATA.calidad.combinaciones}} pares año–estado auditados` }},
];
document.getElementById("kpis").innerHTML = kpiCards.map(c =>
  `<div class="kpi"><div class="label">${{c.label}}</div><div class="value">${{c.value}}</div><div class="sub">${{c.sub}}</div></div>`
).join("");

// 1. Line Chart (SVG nativo)
function renderLineChart() {{
  const W = 580, H = 265, padL = 40, padR = 18, padT = 18, padB = 34;
  const maxY = 65;
  const xs = DATA.tendencia.map((_, i) => padL + i * (W - padL - padR) / (DATA.tendencia.length - 1));
  const yScale = v => H - padB - (v / maxY) * (H - padT - padB);
  const pathOf = key => DATA.tendencia.map((d, i) => `${{i === 0 ? "M" : "L"}}${{xs[i].toFixed(1)}},${{yScale(d[key]).toFixed(1)}}`).join(" ");

  let grid = "";
  for (let v = 0; v <= 60; v += 15) {{
    const y = yScale(v);
    grid += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#e2e8f0" stroke-dasharray="3,3"/>`;
    grid += `<text x="${{padL - 8}}" y="${{y + 4}}" text-anchor="end" font-size="10" fill="#64748b">${{v}}%</text>`;
  }}
  const xLabels = DATA.tendencia.map((d, i) =>
    `<text x="${{xs[i]}}" y="${{H - 12}}" text-anchor="middle" font-size="9.5" fill="#475569">${{d.year}}</text>`
  ).join("");

  const dots = (key, color, label) => DATA.tendencia.map((d, i) =>
    `<circle cx="${{xs[i]}}" cy="${{yScale(d[key])}}" r="4" fill="${{color}}" stroke="white" stroke-width="1.5"
      onmousemove="showTip(event, '<b>${{d.year}} — ${{label}}</b><br>${{d[key]}}%<br>Total año: ${{fmt(d.total_votos)}}')"
      onmouseout="hideTip()" style="cursor:pointer"/>`
  ).join("");

  document.getElementById("line-chart").innerHTML = `
    <svg viewBox="0 0 ${{W}} ${{H}}" style="width:100%;height:auto;display:block;">
      ${{grid}}${{xLabels}}
      <path d="${{pathOf("dem_pct")}}" fill="none" stroke="var(--dem)" stroke-width="2.5"/>
      <path d="${{pathOf("rep_pct")}}" fill="none" stroke="var(--rep)" stroke-width="2.5"/>
      <path d="${{pathOf("third_pct")}}" fill="none" stroke="var(--oth)" stroke-width="2" stroke-dasharray="5,4"/>
      ${{dots("dem_pct", "#2563eb", "Demócrata")}}
      ${{dots("rep_pct", "#dc2626", "Republicano")}}
      ${{dots("third_pct", "#64748b", "3ros partidos")}}
    </svg>`;
}}
renderLineChart();

// 2. Swing states by selected year
const yearSelect = document.getElementById("year-select");
[...DATA.years].reverse().forEach(y => {{
  const opt = document.createElement("option");
  opt.value = y; opt.textContent = y;
  yearSelect.appendChild(opt);
}});
function renderSwing(year) {{
  const rows = DATA.heatmap
    .filter(r => r.year === Number(year))
    .sort((a, b) => a.margin_pct - b.margin_pct)
    .slice(0, 10);
  const maxM = Math.max(...rows.map(r => r.margin_pct), 1);
  document.getElementById("swing-bars").innerHTML = rows.map(r => {{
    const col = r.winner === "DEMOCRAT" ? "#2563eb" : r.winner === "REPUBLICAN" ? "#dc2626" : "#64748b";
    const pctW = Math.max((r.margin_pct / maxM) * 100, 4);
    const abbr = r.winner === "DEMOCRAT" ? "DEM" : r.winner === "REPUBLICAN" ? "REP" : "OTR";
    return `<div class="bar-row" onmousemove="showTip(event, '<b>${{r.state}} (${{r.year}})</b><br>DEM: ${{r.dem_pct}}% · REP: ${{r.rep_pct}}%<br>3ros: ${{r.third_pct}}%<br>Total: ${{fmt(r.totalvotes)}}')" onmouseout="hideTip()">
      <span><b>${{r.state_po}}</b> · ${{r.state.slice(0, 13)}}</span>
      <div class="bar-track"><div class="bar-fill" style="width:${{pctW}}%;background:${{col}}"></div></div>
      <span style="text-align:right;font-variant-numeric:tabular-nums;"><b>${{r.margin_pct.toFixed(2)}} pp</b> (${{abbr}})</span>
    </div>`;
  }}).join("");
}}
yearSelect.addEventListener("change", e => renderSwing(e.target.value));
renderSwing(2020);

// 3. Heatmap 51 x 12
function colorForDiff(diff) {{
  const t = Math.min(Math.abs(diff) / 38, 1);
  if (diff >= 0) {{
    const r = Math.round(240 - t * 203);
    const g = Math.round(244 - t * 145);
    const b = Math.round(255 - t * 20);
    return {{ bg: `rgb(${{r}},${{g}},${{b}})`, fg: t > 0.55 ? "#fff" : "#0f172a" }};
  }} else {{
    const r = Math.round(255 - t * 35);
    const g = Math.round(240 - t * 202);
    const b = Math.round(240 - t * 202);
    return {{ bg: `rgb(${{r}},${{g}},${{b}})`, fg: t > 0.55 ? "#fff" : "#0f172a" }};
  }}
}}
const hmMap = {{}};
DATA.heatmap.forEach(r => {{ hmMap[r.state_po + "_" + r.year] = r; }});
function renderHeatmap(filter = "") {{
  const f = filter.trim().toUpperCase();
  let html = `<table class="hm"><thead><tr><th>Est.</th>` + DATA.years.map(y => `<th>${{y}}</th>`).join("") + `</tr></thead><tbody>`;
  DATA.state_order.forEach(st => {{
    const sample = hmMap[st + "_2020"];
    const hit = f && (st.includes(f) || (sample && sample.state.includes(f)));
    html += `<tr class="${{hit ? "hl" : ""}}"><td class="st">${{st}}</td>`;
    DATA.years.forEach(y => {{
      const cell = hmMap[st + "_" + y];
      if (!cell) {{ html += `<td>—</td>`; return; }}
      const c = colorForDiff(cell.dem_minus_rep_pct);
      const txt = (cell.dem_minus_rep_pct > 0 ? "+" : "") + cell.dem_minus_rep_pct.toFixed(0);
      html += `<td style="background:${{c.bg}};color:${{c.fg}}"
        onmousemove="showTip(event, '<b>${{cell.state}} (${{y}})</b><br>Ganador: ${{cell.winner}}<br>DEM: ${{cell.dem_pct}}% · REP: ${{cell.rep_pct}}%<br>Margen: ${{cell.margin_pct}} pp')"
        onmouseout="hideTip()">${{txt}}</td>`;
    }});
    html += `</tr>`;
  }});
  html += `</tbody></table>`;
  document.getElementById("heatmap").innerHTML = html;
}}
document.getElementById("state-search").addEventListener("input", e => renderHeatmap(e.target.value));
renderHeatmap();

// 4. Flips
document.getElementById("flips-list").innerHTML = DATA.flips.map(f => {{
  const w = (f.flips / 5) * 100;
  return `<div class="bar-row" style="grid-template-columns:130px 1fr 125px;">
    <span><b>${{f.state_po}}</b> · ${{f.state.slice(0, 12)}}</span>
    <div class="bar-track"><div class="bar-fill" style="width:${{w}}%;background:#7c3aed"></div></div>
    <span style="text-align:right;"><b>${{f.flips}} cambios</b></span>
  </div>`;
}}).join("");

// 5. Auditoría calidad
const cal = DATA.calidad;
const auditRows = [
  ["Filas analizadas", fmt(cal.filas), "ok", "Íntegro"],
  ["Duplicados exactos", cal.duplicados, "ok", "Sin duplicados"],
  ["Cuadre totalvotes vs suma", `${{cal.discrepancias}} / ${{cal.combinaciones}}`, "ok", "Cuadre exacto"],
  ["Columna notes nula", `${{fmt(cal.nulos.notes || 0)}} (100%)`, "warn", "Descartar en BI"],
  ["party_detailed nulo", `${{fmt(cal.nulos.party_detailed || 0)}}`, "warn", "Normalizar a NO ESP."],
  ["candidate nulo", `${{fmt(cal.nulos.candidate || 0)}}`, "warn", "Write-in / agrupados"],
  ["writein nulo", `${{cal.nulos.writein || 0}}`, "warn", "Revisar manualmente"],
  ["Comillas dobles escapadas", `${{cal.comillas}} filas`, "warn", "Limpiado en ETL"],
];
document.getElementById("audit-table").innerHTML =
  `<thead><tr><th>Chequeo</th><th>Valor</th><th>Estado</th></tr></thead><tbody>` +
  auditRows.map(([k, v, st, lbl]) =>
    `<tr><td>${{k}}</td><td><b>${{v}}</b></td><td><span class="badge-${{st}}">${{lbl}}</span></td></tr>`
  ).join("") + `</tbody>`;
</script>
</body>
</html>
"""
    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Dashboard HTML interactivo guardado en: {HTML_PATH}")


def main():
    inspect_anomalies()
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    make_static_charts(data)
    build_interactive_html(data)


if __name__ == "__main__":
    main()
