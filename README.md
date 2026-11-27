# FC10 · Palmarés Histórico

Proyecto web en Python con la base de datos `FC10_base_datos.csv` y el logotipo `static/logo_fc10.png`.

## Contenido del paquete
- `app.py`: Servidor web en Python (Flask) con búsqueda y filtro por categoría.
- `build_site.py` e `index.html`: Generador y versión web estática lista para **GitHub Pages** sin necesidad de servidor.
- `FC10_base_datos.csv`: Base de datos histórica (2000–2026).
- `static/logo_fc10.png`: Logotipo FC10.
- `requirements.txt`: Dependencias de Python (`Flask`, `gunicorn`).

## Publicar en GitHub Pages (versión estática lista en `index.html`)
1. Sube todos los archivos de esta carpeta a un repositorio en GitHub.
2. En tu repositorio de GitHub, ve a **Settings → Pages**.
3. En **Build and deployment → Branch**, selecciona `main` y la carpeta `/ (root)`, luego guarda.

## Ejecutar en local con Python (Flask)
```bash
pip install -r requirements.txt
python app.py
```
Abre `http://localhost:5000` en tu navegador.
