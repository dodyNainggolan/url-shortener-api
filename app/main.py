from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from app.core.config import settings
from app.routers import health, urls

tags_metadata = [
    {
        "name": "URL Shortener",
        "description": "Buat tautan pendek, cek analitik klik, dan uji redirect.",
    },
    {
        "name": "Health",
        "description": "Cek status koneksi database dan cache Redis.",
    },
]

api_description = """
Layanan **URL Shortener API** untuk memperpendek URL, melacak klik, dan melihat analitik dasar.

### Cara Mencoba Cepat
1. Buka **`POST /shorten`** → klik **Try it out** → **Execute**.
2. Salin `short_code` dari respons, lalu cek **`GET /analytics/{short_code}`**.
3. Buka `short_url` di tab baru untuk menguji *redirect* (`302`).

🔗 [ReDoc](/redoc) · [Health Check](/health) · [GitHub](https://github.com/dodyNainggolan/url-shortener-api) · [Portfolio](https://dodynainggolan.pages.dev)
"""

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=api_description,
    version="1.0.0",
    openapi_tags=tags_metadata,
    docs_url=None,
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def landing_page():
    return f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>{settings.PROJECT_NAME}</title>
      <style>
        :root {{
          --bg: #0b1020;
          --card: #121a30;
          --text: #e2e8f0;
          --muted: #94a3b8;
          --accent: #38bdf8;
          --border: #1e293b;
        }}
        * {{ box-sizing: border-box; }}
        body {{
          margin: 0;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
          background: var(--bg);
          color: var(--text);
          min-height: 100vh;
          display: grid;
          place-items: center;
          padding: 24px;
        }}
        .card {{
          max-width: 680px;
          width: 100%;
          background: var(--card);
          border: 1px solid var(--border);
          border-radius: 16px;
          padding: 36px;
        }}
        .badge {{
          display: inline-block;
          font-size: 12px;
          color: var(--accent);
          border: 1px solid rgba(56, 189, 248, 0.35);
          padding: 4px 10px;
          border-radius: 999px;
          margin-bottom: 14px;
        }}
        h1 {{ margin: 0 0 10px; font-size: 30px; }}
        p {{ margin: 0 0 24px; color: var(--muted); line-height: 1.6; }}
        .actions {{ display: flex; flex-wrap: wrap; gap: 12px; }}
        a.btn {{
          text-decoration: none;
          padding: 11px 18px;
          border-radius: 10px;
          font-weight: 600;
          font-size: 14px;
        }}
        .primary {{ background: var(--accent); color: #06121e; }}
        .secondary {{ background: #1e293b; color: var(--text); }}
        .meta {{
          margin-top: 28px;
          padding-top: 18px;
          border-top: 1px solid var(--border);
          display: flex;
          flex-wrap: wrap;
          gap: 16px;
          font-size: 13px;
        }}
        .meta a {{ color: var(--muted); text-decoration: none; }}
        .meta a:hover {{ color: var(--text); }}
      </style>
    </head>
    <body>
      <main class="card">
        <span class="badge">FastAPI · REST API</span>
        <h1>{settings.PROJECT_NAME}</h1>
        <p>
          API untuk memperpendek tautan, melakukan redirect, dan memantau statistik klik.
          Gunakan dokumentasi interaktif di bawah untuk langsung mencoba endpoint.
        </p>
        <div class="actions">
          <a class="btn primary" href="/docs">Buka Swagger Docs</a>
          <a class="btn secondary" href="/redoc">Buka ReDoc</a>
          <a class="btn secondary" href="/health">Cek Health</a>
        </div>
        <div class="meta">
          <a href="https://github.com/dodyNainggolan/url-shortener-api" target="_blank" rel="noreferrer">GitHub Repo</a>
          <a href="https://dodynainggolan.pages.dev" target="_blank" rel="noreferrer">Portfolio Hub</a>
        </div>
      </main>
    </body>
    </html>
    """


@app.get("/docs", include_in_schema=False)
def custom_swagger_ui():
    swagger_response = get_swagger_ui_html(
        openapi_url=app.openapi_url or "/openapi.json",
        title=f"{app.title} - Swagger UI",
    )
    html = bytes(swagger_response.body).decode("utf-8")

    theme_snippet = """
    <style>
      body { transition: background-color 0.2s; }
      body.dark-mode { background-color: #1e1e1e; }
      body.dark-mode #swagger-ui { filter: invert(88%) hue-rotate(180deg); }
      body.dark-mode #swagger-ui img,
      body.dark-mode #swagger-ui svg { filter: invert(100%) hue-rotate(180deg); }
      .swagger-theme-toggle {
        position: fixed;
        top: 14px;
        right: 20px;
        z-index: 9999;
        cursor: pointer;
        padding: 8px 14px;
        border-radius: 999px;
        border: 1px solid #475569;
        background: #0f172a;
        color: #f8fafc;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        font-size: 13px;
        font-weight: 600;
        box-shadow: 0 2px 8px rgba(0,0,0,0.25);
      }
    </style>
    <button id="swagger-theme-btn" class="swagger-theme-toggle" type="button">☀️ Light Mode</button>
    <script>
      (function () {
        const btn = document.getElementById('swagger-theme-btn');
        const applyTheme = (mode) => {
          const isDark = mode === 'dark';
          document.body.classList.toggle('dark-mode', isDark);
          btn.textContent = isDark ? '☀️ Light Mode' : '🌙 Dark Mode';
          btn.style.background = isDark ? '#0f172a' : '#ffffff';
          btn.style.color = isDark ? '#f8fafc' : '#0f172a';
          localStorage.setItem('swagger-theme', mode);
        };
        applyTheme(localStorage.getItem('swagger-theme') || 'dark');
        btn.addEventListener('click', () => {
          const next = document.body.classList.contains('dark-mode') ? 'light' : 'dark';
          applyTheme(next);
        });
      })();
    </script>
    """
    return HTMLResponse(content=html.replace("</body>", f"{theme_snippet}</body>"))


app.include_router(health.router)
app.include_router(urls.router)
