import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "FC10_base_datos.csv"
OUT_HTML = BASE_DIR / "index.html"

CATEGORIAS = [
    "Ganadores de Balón de Oro",
    "Ganadores de Champions League",
    "Ganadores de Bota de Oro",
    "Ganadores de Liga MX",
]


def main():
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
            item = {"anio": anio}
            for col in CATEGORIAS:
                val = (row.get(col) or "").strip()
                partes = val.split(" ", 1)
                item[col] = partes[1].strip() if (partes and partes[0].isdigit() and len(partes) > 1) else val
            registros.append(item)

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>FC10 · Palmarés Histórico (2000–2026)</title>
  <style>
    :root {{
      --bg: #f6f7f9;
      --card: #ffffff;
      --ink: #111315;
      --muted: #5c6470;
      --line: #e4e7ec;
      --accent: #111315;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.5;
    }}
    header {{
      background: var(--card);
      border-bottom: 1px solid var(--line);
      padding: 1.25rem 1.5rem;
      position: sticky;
      top: 0;
      z-index: 10;
    }}
    .header-inner {{
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      flex-wrap: wrap;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 1rem;
    }}
    .brand img {{
      height: 44px;
      width: auto;
      object-fit: contain;
    }}
    .brand-sub {{
      font-size: 0.85rem;
      color: var(--muted);
    }}
    .controls {{
      max-width: 1200px;
      margin: 1.5rem auto 1rem;
      padding: 0 1.5rem;
      display: flex;
      gap: 0.75rem;
      flex-wrap: wrap;
    }}
    input, select {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 0.65rem 0.9rem;
      font-size: 0.95rem;
      color: var(--ink);
    }}
    input {{ flex: 1; min-width: 220px; }}
    .container {{
      max-width: 1200px;
      margin: 0 auto 3rem;
      padding: 0 1.5rem;
    }}
    .table-wrap {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 12px;
      overflow-x: auto;
      box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      text-align: left;
      font-size: 0.92rem;
    }}
    th {{
      background: #fafafa;
      border-bottom: 1px solid var(--line);
      padding: 0.9rem 1rem;
      font-weight: 700;
      white-space: nowrap;
    }}
    td {{
      padding: 0.8rem 1rem;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    tr:last-child td {{ border-bottom: none; }}
    tr:hover td {{ background: #f9fafb; }}
    .year-badge {{
      display: inline-block;
      background: var(--accent);
      color: #fff;
      font-weight: 700;
      font-size: 0.8rem;
      padding: 0.2rem 0.55rem;
      border-radius: 6px;
    }}
    .meta {{
      font-size: 0.85rem;
      color: var(--muted);
      margin-bottom: 0.75rem;
    }}
  </style>
</head>
<body>
  <header>
    <div class="header-inner">
      <div class="brand">
        <img src="static/logo_fc10.png" alt="Logo FC10" />
        <div>
          <strong>Palmarés FC10</strong>
          <div class="brand-sub">Balón de Oro · Champions League · Bota de Oro · Liga MX</div>
        </div>
      </div>
      <div class="brand-sub" id="totalCount"></div>
    </div>
  </header>

  <div class="controls">
    <input
      type="text"
      id="searchInput"
      placeholder="Buscar jugador, club o año (ej. Messi, Real Madrid, Toluca, 2024)..."
    />
    <select id="categorySelect">
      <option value="todas">Todas las categorías</option>
      <option value="Ganadores de Balón de Oro">Ganadores de Balón de Oro</option>
      <option value="Ganadores de Champions League">Ganadores de Champions League</option>
      <option value="Ganadores de Bota de Oro">Ganadores de Bota de Oro</option>
      <option value="Ganadores de Liga MX">Ganadores de Liga MX</option>
    </select>
  </div>

  <main class="container">
    <div class="meta" id="metaCount"></div>
    <div class="table-wrap">
      <table>
        <thead id="tableHead"></thead>
        <tbody id="tableBody"></tbody>
      </table>
    </div>
  </main>

  <script>
    const DATA = {json.dumps(registros, ensure_ascii=False)};
    const ALL_CATS = {json.dumps(CATEGORIAS, ensure_ascii=False)};

    const searchInput = document.getElementById("searchInput");
    const categorySelect = document.getElementById("categorySelect");
    const tableHead = document.getElementById("tableHead");
    const tableBody = document.getElementById("tableBody");
    const metaCount = document.getElementById("metaCount");
    const totalCount = document.getElementById("totalCount");

    totalCount.textContent = `${{DATA.length}} temporadas registradas`;

    function render() {{
      const q = searchInput.value.trim().toLowerCase();
      const cat = categorySelect.value;
      const visibleCats = cat === "todas" ? ALL_CATS : [cat];

      tableHead.innerHTML = `<tr><th>Año</th>${{visibleCats.map(c => `<th>${{c}}</th>`).join("")}}</tr>`;

      const filtered = DATA.filter(r => {{
        if (!q) return true;
        const pool = visibleCats.map(c => r[c] || "").join(" ") + " " + (r.anio || "");
        return pool.toLowerCase().includes(q);
      }});

      metaCount.textContent = `Mostrando ${{filtered.length}} resultados`;

      if (!filtered.length) {{
        tableBody.innerHTML = `<tr><td colspan="${{visibleCats.length + 1}}">No se encontraron registros con ese filtro.</td></tr>`;
        return;
      }}

      tableBody.innerHTML = filtered.map(r => `
        <tr>
          <td><span class="year-badge">${{r.anio}}</span></td>
          ${{visibleCats.map(c => `<td>${{r[c] || ""}}</td>`).join("")}}
        </tr>
      `).join("");
    }}

    searchInput.addEventListener("input", render);
    categorySelect.addEventListener("change", render);
    render();
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print("Generated index.html successfully.")


if __name__ == "__main__":
    main()
