import csv
from pathlib import Path
from flask import Flask, render_template_string, request, send_from_directory

app = Flask(__name__, static_folder="static")

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "FC10_base_datos.csv"

CATEGORIAS = [
    "Ganadores de Balón de Oro",
    "Ganadores de Champions League",
    "Ganadores de Bota de Oro",
    "Ganadores de Liga MX",
]


def cargar_registros():
    registros = []
    with open(CSV_PATH, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            anio = ""
            for col in CATEGORIAS:
                val = (row.get(col) or "").strip()
                partes = val.split(" ", 1)
                if partes and partes[0].isdigit():
                    anio = partes[0]
                    break

            limpio = {"anio": anio}
            for col in CATEGORIAS:
                val = (row.get(col) or "").strip()
                partes = val.split(" ", 1)
                if partes and partes[0].isdigit() and len(partes) > 1:
                    limpio[col] = partes[1].strip()
                else:
                    limpio[col] = val
            registros.append(limpio)
    return registros


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>FC10 · Palmarés Histórico (2000–2026)</title>
  <style>
    :root {
      --bg: #f6f7f9;
      --card: #ffffff;
      --ink: #111315;
      --muted: #5c6470;
      --line: #e4e7ec;
      --accent: #111315;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.5;
    }
    header {
      background: var(--card);
      border-bottom: 1px solid var(--line);
      padding: 1.25rem 1.5rem;
      position: sticky;
      top: 0;
      z-index: 10;
    }
    .header-inner {
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 1rem;
    }
    .brand img {
      height: 44px;
      width: auto;
      object-fit: contain;
    }
    .brand-sub {
      font-size: 0.85rem;
      color: var(--muted);
    }
    .controls {
      max-width: 1200px;
      margin: 1.5rem auto 1rem;
      padding: 0 1.5rem;
      display: flex;
      gap: 0.75rem;
      flex-wrap: wrap;
    }
    input, select {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 0.65rem 0.9rem;
      font-size: 0.95rem;
      color: var(--ink);
    }
    input { flex: 1; min-width: 220px; }
    .container {
      max-width: 1200px;
      margin: 0 auto 3rem;
      padding: 0 1.5rem;
    }
    .table-wrap {
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 12px;
      overflow-x: auto;
      box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      text-align: left;
      font-size: 0.92rem;
    }
    th {
      background: #fafafa;
      border-bottom: 1px solid var(--line);
      padding: 0.9rem 1rem;
      font-weight: 700;
      white-space: nowrap;
    }
    td {
      padding: 0.8rem 1rem;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }
    tr:last-child td { border-bottom: none; }
    tr:hover td { background: #f9fafb; }
    .year-badge {
      display: inline-block;
      background: var(--accent);
      color: #fff;
      font-weight: 700;
      font-size: 0.8rem;
      padding: 0.2rem 0.55rem;
      border-radius: 6px;
    }
    .meta {
      font-size: 0.85rem;
      color: var(--muted);
      margin-bottom: 0.75rem;
    }
  </style>
</head>
<body>
  <header>
    <div class="header-inner">
      <div class="brand">
        <img src="{{ url_for('static', filename='logo_fc10.png') }}" alt="Logo FC10" />
        <div>
          <strong>Palmarés FC10</strong>
          <div class="brand-sub">Balón de Oro · Champions League · Bota de Oro · Liga MX</div>
        </div>
      </div>
      <div class="brand-sub">{{ total }} temporadas registradas</div>
    </div>
  </header>

  <form class="controls" method="get" action="/">
    <input
      type="text"
      name="q"
      value="{{ q }}"
      placeholder="Buscar jugador, club o año (ej. Messi, Real Madrid, Toluca, 2024)..."
    />
    <select name="categoria">
      <option value="todas" {% if categoria == 'todas' %}selected{% endif %}>Todas las categorías</option>
      {% for cat in categorias %}
      <option value="{{ cat }}" {% if categoria == cat %}selected{% endif %}>{{ cat }}</option>
      {% endfor %}
    </select>
    <button type="submit" style="background:#111315;color:#fff;border:none;border-radius:8px;padding:0.65rem 1.1rem;cursor:pointer;font-weight:600;">
      Filtrar
    </button>
  </form>

  <main class="container">
    <div class="meta">Mostrando {{ registros|length }} resultados</div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Año</th>
            {% for cat in categorias_visibles %}
            <th>{{ cat }}</th>
            {% endfor %}
          </tr>
        </thead>
        <tbody>
          {% for r in registros %}
          <tr>
            <td><span class="year-badge">{{ r.anio }}</span></td>
            {% for cat in categorias_visibles %}
            <td>{{ r[cat] }}</td>
            {% endfor %}
          </tr>
          {% else %}
          <tr>
            <td colspan="{{ categorias_visibles|length + 1 }}">No se encontraron registros con ese filtro.</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </main>
</body>
</html>
"""


@app.route("/")
def index():
    q = (request.args.get("q") or "").strip().lower()
    categoria = request.args.get("categoria") or "todas"

    datos = cargar_registros()
    categorias_visibles = CATEGORIAS if categoria == "todas" else [categoria]

    if q:
        filtrados = []
        for r in datos:
            texto = " ".join(str(v) for v in r.values()).lower()
            if q in texto:
                filtrados.append(r)
        datos = filtrados

    return render_template_string(
        HTML_TEMPLATE,
        registros=datos,
        total=len(cargar_registros()),
        categorias=CATEGORIAS,
        categorias_visibles=categorias_visibles,
        q=request.args.get("q") or "",
        categoria=categoria,
    )


@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(app.static_folder, filename)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
