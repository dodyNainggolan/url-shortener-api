import os

# Paksa pakai SQLite lokal & matikan Redis khusus selama testing
os.environ["DATABASE_URL"] = "sqlite:///./test_shortener.db"
os.environ["UPSTASH_REDIS_REST_URL"] = ""
os.environ["UPSTASH_REDIS_REST_TOKEN"] = ""

import pytest
from fastapi.testclient import TestClient
from app.db.session import Base, engine
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_and_teardown_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"


def test_shorten_redirect_and_analytics():
    # 1. Buat short URL (auto Base62)
    create_res = client.post(
        "/shorten",
        json={"original_url": "https://github.com/dodyNainggolan"},
    )
    assert create_res.status_code == 201
    short_code = create_res.json()["short_code"]
    assert len(short_code) >= 4

    # 2. Tes redirect 302 (follow_redirects=False agar cek header Location)
    redirect_res = client.get(f"/{short_code}", follow_redirects=False)
    assert redirect_res.status_code == 302
    assert redirect_res.headers["location"] == "https://github.com/dodyNainggolan"

    # 3. Cek apakah klik tercatat di analytics
    analytics_res = client.get(f"/analytics/{short_code}")
    assert analytics_res.status_code == 200
    analytics_data = analytics_res.json()
    assert analytics_data["total_clicks"] == 1
    assert len(analytics_data["recent_clicks"]) == 1


def test_custom_alias_and_duplicate_conflict():
    payload = {
        "original_url": "https://dodynainggolan.pages.dev",
        "custom_alias": "porto-dody",
    }
    res1 = client.post("/shorten", json=payload)
    assert res1.status_code == 201
    assert res1.json()["short_code"] == "porto-dody"

    # Alias yang sama harus ditolak (409 Conflict)
    res2 = client.post("/shorten", json=payload)
    assert res2.status_code == 409


def test_reserved_alias_rejected():
    res = client.post(
        "/shorten",
        json={"original_url": "https://example.com", "custom_alias": "health"},
    )
    assert res.status_code == 400