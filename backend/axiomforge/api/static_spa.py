# backend/axiomforge/api/static_spa.py
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


def mount_spa(app: FastAPI, dist_dir: Path) -> bool:
    """Mount built Vite SPA bundle on the same origin without shadowing /api/* or /health."""
    dist_root = Path(dist_dir).resolve()
    index_file = dist_root / "index.html"
    if not index_file.is_file() and Path(dist_dir) == Path("frontend/dist"):
        repo_fallback = (Path(__file__).resolve().parents[3] / "frontend" / "dist").resolve()
        if (repo_fallback / "index.html").is_file():
            dist_root = repo_fallback
            index_file = dist_root / "index.html"
    if not index_file.is_file():
        return False

    assets_dir = dist_root / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="spa-assets")

    @app.get("/", include_in_schema=False)
    async def spa_root() -> FileResponse:
        return FileResponse(index_file)

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str) -> FileResponse:
        clean = full_path.lstrip("/")
        if (
            clean == "api"
            or clean.startswith("api/")
            or clean in ("health", "docs", "redoc", "openapi.json")
        ):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = (dist_root / clean).resolve()
        if candidate.is_relative_to(dist_root) and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(index_file)

    return True
