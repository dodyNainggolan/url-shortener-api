from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from app.core.config import settings
from app.routers import health, urls

app = FastAPI(
    title=settings.PROJECT_NAME,
    docs_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
      body.dark-mode #swagger-ui img { filter: invert(100%) hue-rotate(180deg); }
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