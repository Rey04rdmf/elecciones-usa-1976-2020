import csv
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "1976-2020-president.csv"
DB_PATH = BASE_DIR / "president_1976_2020.db"
OUT_JSON = BASE_DIR / "resumen_president.json"


def norm_null(val: str):
    if val is None:
        return None
    v = val.strip()
    if v == "" or v.upper() == "NA":
        return None
    return v


def main():
    rows = []
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        for r in reader:
            rows.append(r)

    total_rows = len(rows)

    # 1. Perfilado (ADN de columnas)
    null_counts = Counter()
    distinct_vals = defaultdict(set)
    seen_tuples = set()
    exact_dupes = 0

    for r in rows:
        tup = tuple(r[c] for c in columns)
        if tup in seen_tuples:
            exact_dupes += 1
        seen_tuples.add(tup)
        for c in columns:
            v = norm_null(r[c])
            if v is None:
                null_counts[c] += 1
            else:
                distinct_vals[c].add(v)

    years = sorted(int(y) for y in distinct_vals["year"])
    states = sorted(distinct_vals["state"])

    # 2. Limpieza y parseo
    cleaned = []
    state_meta = {}
    writein_true = 0
    candidate_missing_rows = 0
    party_det_missing_rows = 0
    negative_votes = 0
    quote_escape_anomalies = 0

    # Para auditoría de totales por (year, state)
    grouped_votes = defaultdict(list)
    grouped_totalvotes = defaultdict(set)

    for r in rows:
        year = int(r["year"])
        state = r["state"].strip().upper()
        state_po = r["state_po"].strip().upper()
        state_fips = int(r["state_fips"])
        state_meta[state_po] = (state, state_fips)

        cand = norm_null(r["candidate"])
        if cand is None:
            candidate_missing_rows += 1
            cand_clean = "NO ESPECIFICADO"
        else:
            if '""' in cand:
                quote_escape_anomalies += 1
            cand_clean = cand.replace('""', '"').strip()

        party_det = norm_null(r["party_detailed"])
        if party_det is None:
            party_det_missing_rows += 1
            party_det_clean = "NO ESPECIFICADO"
        else:
            party_det_clean = party_det.strip().upper()

        party_simp = (norm_null(r["party_simplified"]) or "OTHER").upper()
        writein = r["writein"].strip().upper() == "TRUE"
        if writein:
            writein_true += 1

        cvotes = int(float(r["candidatevotes"]))
        tvotes = int(float(r["totalvotes"]))
        if cvotes < 0 or tvotes < 0:
            negative_votes += 1

        notes = norm_null(r["notes"])

        rec = {
            "year": year,
            "state": state,
            "state_po": state_po,
            "state_fips": state_fips,
            "candidate": cand_clean,
            "candidate_raw_null": 1 if cand is None else 0,
            "party_detailed": party_det_clean,
            "party_simplified": party_simp,
            "writein": 1 if writein else 0,
            "candidatevotes": cvotes,
            "totalvotes": tvotes,
            "version": norm_null(r["version"]) or "",
            "notes": notes,
        }
        cleaned.append(rec)
        grouped_votes[(year, state_po)].append(cvotes)
        grouped_totalvotes[(year, state_po)].add(tvotes)

    # Revisar inconsistencias de totalvotes
    multi_totalvotes = []
    sum_mismatch = []
    for (y, st), tv_set in sorted(grouped_totalvotes.items()):
        if len(tv_set) > 1:
            multi_totalvotes.append({"year": y, "state_po": st, "values": sorted(tv_set)})
        reported = max(tv_set)
        summed = sum(grouped_votes[(y, st)])
        diff = reported - summed
        if diff != 0:
            sum_mismatch.append(
                {
                    "year": y,
                    "state_po": st,
                    "state": state_meta[st][0],
                    "totalvotes_reportado": reported,
                    "suma_candidatos": summed,
                    "diferencia": diff,
                }
            )

    # 3. Persistencia SQLite limpia (Punto 1: WAL + FK + modelo estrella simple)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")

    conn.executescript(
        """
        CREATE TABLE dim_estado (
            id_estado INTEGER PRIMARY KEY AUTOINCREMENT,
            state_po TEXT NOT NULL UNIQUE,
            state_name TEXT NOT NULL,
            state_fips INTEGER NOT NULL UNIQUE
        );

        CREATE TABLE dim_partido (
            id_partido INTEGER PRIMARY KEY AUTOINCREMENT,
            party_simplified TEXT NOT NULL UNIQUE
        );

        CREATE TABLE dim_eleccion (
            year INTEGER PRIMARY KEY,
            office TEXT NOT NULL
        );

        CREATE TABLE fact_votos_presidenciales (
            id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER NOT NULL REFERENCES dim_eleccion(year),
            id_estado INTEGER NOT NULL REFERENCES dim_estado(id_estado),
            id_partido INTEGER NOT NULL REFERENCES dim_partido(id_partido),
            candidate TEXT NOT NULL,
            candidate_raw_null INTEGER NOT NULL CHECK (candidate_raw_null IN (0, 1)),
            party_detailed TEXT NOT NULL,
            writein INTEGER NOT NULL CHECK (writein IN (0, 1)),
            candidatevotes INTEGER NOT NULL CHECK (candidatevotes >= 0),
            totalvotes_estado INTEGER NOT NULL CHECK (totalvotes_estado >= 0),
            notes TEXT
        );

        CREATE INDEX idx_fact_year_estado ON fact_votos_presidenciales(year, id_estado);
        CREATE INDEX idx_fact_partido ON fact_votos_presidenciales(id_partido);
        """
    )

    for st_po, (st_name, st_fips) in sorted(state_meta.items()):
        conn.execute(
            "INSERT INTO dim_estado (state_po, state_name, state_fips) VALUES (?, ?, ?)",
            (st_po, st_name, st_fips),
        )
    estado_id = dict(conn.execute("SELECT state_po, id_estado FROM dim_estado").fetchall())

    for p in sorted(distinct_vals["party_simplified"]):
        conn.execute("INSERT INTO dim_partido (party_simplified) VALUES (?)", (p.upper(),))
    partido_id = dict(conn.execute("SELECT party_simplified, id_partido FROM dim_partido").fetchall())

    for y in years:
        conn.execute("INSERT INTO dim_eleccion (year, office) VALUES (?, ?)", (y, "US PRESIDENT"))

    conn.executemany(
        """
        INSERT INTO fact_votos_presidenciales (
            year, id_estado, id_partido, candidate, candidate_raw_null,
            party_detailed, writein, candidatevotes, totalvotes_estado, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                r["year"],
                estado_id[r["state_po"]],
                partido_id[r["party_simplified"]],
                r["candidate"],
                r["candidate_raw_null"],
                r["party_detailed"],
                r["writein"],
                r["candidatevotes"],
                r["totalvotes"],
                r["notes"],
            )
            for r in cleaned
        ],
    )

    # Vistas analíticas (Punto 0)
    conn.executescript(
        """
        CREATE VIEW vw_voto_nacional_anio AS
        SELECT
            f.year,
            p.party_simplified,
            SUM(f.candidatevotes) AS votos_partido,
            ROUND(100.0 * SUM(f.candidatevotes) / SUM(SUM(f.candidatevotes)) OVER (PARTITION BY f.year), 2) AS pct_voto
        FROM fact_votos_presidenciales f
        JOIN dim_partido p ON p.id_partido = f.id_partido
        GROUP BY f.year, p.party_simplified
        ORDER BY f.year, votos_partido DESC;

        CREATE VIEW vw_voto_estado_partido AS
        SELECT
            f.year,
            e.state_po,
            e.state_name,
            p.party_simplified,
            SUM(f.candidatevotes) AS votos_partido,
            MAX(f.totalvotes_estado) AS totalvotes_estado,
            ROUND(100.0 * SUM(f.candidatevotes) / MAX(f.totalvotes_estado), 2) AS pct_sobre_total
        FROM fact_votos_presidenciales f
        JOIN dim_estado e ON e.id_estado = f.id_estado
        JOIN dim_partido p ON p.id_partido = f.id_partido
        GROUP BY f.year, e.state_po, e.state_name, p.party_simplified;

        CREATE VIEW vw_auditoria_totales AS
        SELECT
            f.year,
            e.state_po,
            e.state_name,
            MAX(f.totalvotes_estado) AS totalvotes_reportado,
            SUM(f.candidatevotes) AS suma_candidatos,
            MAX(f.totalvotes_estado) - SUM(f.candidatevotes) AS diferencia
        FROM fact_votos_presidenciales f
        JOIN dim_estado e ON e.id_estado = f.id_estado
        GROUP BY f.year, e.state_po, e.state_name
        HAVING diferencia != 0;
        """
    )
    conn.commit()

    # 4. Métricas reales para el JSON / Dashboard / Memoria
    # Evolución nacional por año
    nat_by_year = defaultdict(dict)
    nat_totals = defaultdict(int)
    for y, party, votes, pct in conn.execute(
        "SELECT year, party_simplified, votos_partido, pct_voto FROM vw_voto_nacional_anio"
    ).fetchall():
        nat_by_year[y][party] = {"votos": votes, "pct": pct}
        nat_totals[y] += votes

    # Ganador y margen por (year, state)
    state_year_party = defaultdict(lambda: defaultdict(int))
    state_year_total = {}
    for y, st_po, st_name, party, votes, tot in conn.execute(
        "SELECT year, state_po, state_name, party_simplified, votos_partido, totalvotes_estado FROM vw_voto_estado_partido"
    ).fetchall():
        state_year_party[(y, st_po)][party] += votes
        state_year_total[(y, st_po)] = tot

    # Nota: para el ganador por estado usamos solo candidatos DEM vs REP y también el ganador absoluto
    heatmap = []
    state_winners = defaultdict(dict)
    swing_2020 = []
    closest_all_time = []
    for (y, st_po), pdict in sorted(state_year_party.items()):
        tot = state_year_total[(y, st_po)]
        ranked = sorted(pdict.items(), key=lambda x: x[1], reverse=True)
        w_party, w_votes = ranked[0]
        r_party, r_votes = ranked[1] if len(ranked) > 1 else ("NONE", 0)
        dem = pdict.get("DEMOCRAT", 0)
        rep = pdict.get("REPUBLICAN", 0)
        lib = pdict.get("LIBERTARIAN", 0)
        oth = pdict.get("OTHER", 0)
        margin_pct = round(100.0 * (w_votes - r_votes) / tot, 2) if tot else 0.0
        dem_minus_rep_pct = round(100.0 * (dem - rep) / tot, 2) if tot else 0.0

        state_winners[st_po][y] = w_party
        entry = {
            "year": y,
            "state_po": st_po,
            "state": state_meta[st_po][0],
            "winner": w_party,
            "winner_pct": round(100.0 * w_votes / tot, 2) if tot else 0.0,
            "runner_up": r_party,
            "margin_pct": margin_pct,
            "dem_pct": round(100.0 * dem / tot, 2) if tot else 0.0,
            "rep_pct": round(100.0 * rep / tot, 2) if tot else 0.0,
            "third_pct": round(100.0 * (lib + oth) / tot, 2) if tot else 0.0,
            "dem_minus_rep_pct": dem_minus_rep_pct,
            "totalvotes": tot,
        }
        heatmap.append(entry)
        closest_all_time.append(entry)
        if y == 2020:
            swing_2020.append(entry)

    swing_2020_sorted = sorted(swing_2020, key=lambda x: x["margin_pct"])[:12]
    closest_all_time_sorted = sorted(closest_all_time, key=lambda x: x["margin_pct"])[:10]

    # Conteo de cambios de partido (flips) por estado entre elecciones consecutivas
    flips_by_state = []
    for st_po in sorted(state_meta.keys()):
        flips = 0
        for i in range(1, len(years)):
            prev_w = state_winners[st_po].get(years[i - 1])
            curr_w = state_winners[st_po].get(years[i])
            if prev_w and curr_w and prev_w != curr_w:
                flips += 1
        flips_by_state.append(
            {
                "state_po": st_po,
                "state": state_meta[st_po][0],
                "flips": flips,
                "w_1976": state_winners[st_po].get(1976),
                "w_2020": state_winners[st_po].get(2020),
            }
        )
    flips_sorted = sorted(flips_by_state, key=lambda x: (-x["flips"], x["state_po"]))

    # Terceros partidos (picos históricos)
    third_party_trend = []
    for y in years:
        d = nat_by_year[y]
        lib_pct = d.get("LIBERTARIAN", {}).get("pct", 0.0)
        oth_pct = d.get("OTHER", {}).get("pct", 0.0)
        dem_pct = d.get("DEMOCRAT", {}).get("pct", 0.0)
        rep_pct = d.get("REPUBLICAN", {}).get("pct", 0.0)
        third_party_trend.append(
            {
                "year": y,
                "total_votos": nat_totals[y],
                "dem_pct": dem_pct,
                "rep_pct": rep_pct,
                "lib_pct": lib_pct,
                "oth_pct": oth_pct,
                "third_pct": round(lib_pct + oth_pct, 2),
                "dem_votos": d.get("DEMOCRAT", {}).get("votos", 0),
                "rep_votos": d.get("REPUBLICAN", {}).get("votos", 0),
                "third_votos": d.get("LIBERTARIAN", {}).get("votos", 0) + d.get("OTHER", {}).get("votos", 0),
            }
        )

    # Chequeo de estados-año totales
    state_year_count = len(grouped_totalvotes)
    total_popular_votes_all = sum(nat_totals.values())
    total_pop_2020 = nat_totals[2020]
    total_pop_1976 = nat_totals[1976]
    growth_pct = round(100.0 * (total_pop_2020 - total_pop_1976) / total_pop_1976, 1)

    summary = {
        "archivo": CSV_PATH.name,
        "filas": total_rows,
        "columnas": columns,
        "duplicados_exactos": exact_dupes,
        "nulos_por_columna": {c: null_counts[c] for c in columns if null_counts[c] > 0},
        "anios": years,
        "num_anios": len(years),
        "num_estados_incluido_dc": len(states),
        "combinaciones_anio_estado": state_year_count,
        "votos_totales_1976_2020": total_popular_votes_all,
        "votos_1976": total_pop_1976,
        "votos_2020": total_pop_2020,
        "crecimiento_votos_1976_2020_pct": growth_pct,
        "registros_writein_true": writein_true,
        "registros_candidato_nulo": candidate_missing_rows,
        "registros_party_detailed_nulo": party_det_missing_rows,
        "votos_negativos": negative_votes,
        "anomalias_comillas_dobles": quote_escape_anomalies,
        "multiples_totalvotes_en_estado_anio": len(multi_totalvotes),
        "discrepancias_totalvotes_vs_suma": len(sum_mismatch),
        "top_discrepancias": sorted(sum_mismatch, key=lambda x: abs(x["diferencia"]), reverse=True)[:10],
        "tendencia_nacional": third_party_trend,
        "swing_2020_top12": swing_2020_sorted,
        "mas_renidos_historico_top10": closest_all_time_sorted,
        "flips_por_estado": flips_sorted,
        "heatmap": heatmap,
    }

    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    conn.close()

    # Resumen consola
    print(f"Filas: {total_rows} | Columnas: {len(columns)} | Duplicados exactos: {exact_dupes}")
    print(f"Años: {years[0]}-{years[-1]} ({len(years)} elecciones) | Estados/DC: {len(states)} | Combinaciones año-estado: {state_year_count}")
    print(f"Nulos por columna: {summary['nulos_por_columna']}")
    print(f"Write-in TRUE: {writein_true} | Comillas dobles '': {quote_escape_anomalies} | Votos negativos: {negative_votes}")
    print(f"Discrepancias totalvotes vs sum(candidatevotes): {len(sum_mismatch)} de {state_year_count}")
    print(f"Votos 1976: {total_pop_1976:,} | Votos 2020: {total_pop_2020:,} (+{growth_pct}%) | Acumulado: {total_popular_votes_all:,}")
    print("\nTop 5 más reñidos 2020:")
    for s in swing_2020_sorted[:5]:
        print(f"  {s['state_po']} ({s['state']}): {s['winner']} por {s['margin_pct']} pp (DEM {s['dem_pct']}% vs REP {s['rep_pct']}%)")
    print("\nTop 5 estados con más cambios de partido (1976-2020):")
    for f in flips_sorted[:5]:
        print(f"  {f['state_po']}: {f['flips']} flips (1976={f['w_1976']} -> 2020={f['w_2020']})")
    print("\nTop 5 discrepancias de suma:")
    for d in summary["top_discrepancias"][:5]:
        print(f"  {d['year']} {d['state_po']}: reportado={d['totalvotes_reportado']:,}, suma={d['suma_candidatos']:,}, diff={d['diferencia']:,}")
    print(f"\nSQLite generado: {DB_PATH}")
    print(f"JSON generado: {OUT_JSON}")


if __name__ == "__main__":
    main()
