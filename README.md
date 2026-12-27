# URL Shortener & Click Analytics API

High-performance URL shortener and click analytics REST API built with **FastAPI**, **PostgreSQL (Neon)**, and **Upstash Redis**.

🌐 **Live Base URL:** [url-shortener-api-bay.vercel.app](https://url-shortener-api-bay.vercel.app)  
📚 **Swagger Docs:** [url-shortener-api-bay.vercel.app/docs](https://url-shortener-api-bay.vercel.app/docs)  
💚 **Health Check:** [url-shortener-api-bay.vercel.app/health](https://url-shortener-api-bay.vercel.app/health)  
🚀 **Live Demo (Portfolio Hub):** [dodynainggolan.pages.dev](https://dodynainggolan.pages.dev)

---

## Key Features

- **Base62 Encoding & Custom Aliases:** Generates compact short codes or accepts validated custom aliases (3–20 alphanumeric, `-`, or `_`).
- **Cache-Aside Pattern (Redis):** Fast redirects (`302`) served via Upstash Redis to minimize database reads.
- **IP-Based Rate Limiting:** Protects `POST /shorten` from spam and abuse using Redis counters.
- **Non-Blocking Click Analytics:** Logs click timestamps, user agents, and referers via FastAPI Background Tasks without slowing down redirects.
- **Database Migrations & Testing:** Managed with Alembic migrations and covered by Pytest.
- **Dark Mode Swagger UI:** Custom Swagger UI theme toggle stored in `localStorage`.

---

## Main Endpoints

| Method | Endpoint                  | Description                                                       |
| :----- | :------------------------ | :---------------------------------------------------------------- |
| `POST` | `/shorten`                | Create a shortened URL (`original_url`, optional `custom_alias`)  |
| `GET`  | `/{short_code}`           | Redirect (`302`) to the original URL and log click asynchronously |
| `GET`  | `/analytics/{short_code}` | Retrieve total clicks and recent click logs                       |
| `GET`  | `/health`                 | Check PostgreSQL and Redis connectivity                           |

---

## Project Structure

```text
.
├── alembic/          # Database migrations
├── app/              # FastAPI application (core, db, models, routers, schemas, services)
├── tests/            # Automated tests (Pytest)
├── alembic.ini
├── requirements.txt
└── vercel.json
```
