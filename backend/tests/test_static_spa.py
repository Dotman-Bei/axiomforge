# backend/tests/test_static_spa.py
from pathlib import Path
import httpx
import pytest

from axiomforge.api.app import create_app
from axiomforge.api.config import Settings
from axiomforge.api.static_spa import mount_spa


@pytest.mark.asyncio
async def test_single_origin_spa_routes_and_api_404_isolation(tmp_path: Path) -> None:
    dist = tmp_path / "dist"
    assets = dist / "assets"
    assets.mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><html><body>AxiomForge SPA</body></html>", encoding="utf-8")
    (assets / "bundle.js").write_text("console.log('ok');", encoding="utf-8")

    settings = Settings(db_path=tmp_path / "spa.db", frontend_dist=dist)
    app = create_app(settings=settings)
    assert callable(mount_spa)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        root = await client.get("/")
        assert root.status_code == 200
        assert "AxiomForge SPA" in root.text

        app_route = await client.get("/app")
        assert app_route.status_code == 200
        assert "AxiomForge SPA" in app_route.text

        asset = await client.get("/assets/bundle.js")
        assert asset.status_code == 200
        assert "console.log" in asset.text

        # Missing /api/* routes MUST remain JSON 404, never SPA index.html
        missing_api = await client.get("/api/v1/does-not-exist")
        assert missing_api.status_code == 404
        assert "AxiomForge SPA" not in missing_api.text

        # /health remains JSON
        health = await client.get("/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
