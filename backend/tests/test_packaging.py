# backend/tests/test_packaging.py
from pathlib import Path


def test_single_origin_docker_and_cloud_packaging_files() -> None:
    root = Path(__file__).resolve().parents[2]
    dockerfile = (root / "Dockerfile").read_text(encoding="utf-8")
    assert "FROM node:22-slim" in dockerfile
    assert "FROM python:3.12-slim" in dockerfile
    assert "AXIOMFORGE_FRONTEND_DIST=/app/frontend/dist" in dockerfile
    assert "AXIOMFORGE_TRUST_PROXY=true" in dockerfile
    assert "${PORT:-8000}" in dockerfile
    assert "--proxy-headers" in dockerfile
    assert "sh -c" in dockerfile

    render_yaml = (root / "render.yaml").read_text(encoding="utf-8")
    assert "runtime: docker" in render_yaml
    assert "healthCheckPath: /health" in render_yaml
    assert "GEMINI_API_KEY" in render_yaml
    assert "GROQ_API_KEY" in render_yaml

    fly_toml = (root / "fly.toml").read_text(encoding="utf-8")
    assert "internal_port = 8000" in fly_toml
    assert 'path = "/health"' in fly_toml

    env_ex = (root / ".env.example").read_text(encoding="utf-8")
    for var_name in (
        "GEMINI_API_KEY=",
        "GROQ_API_KEY=",
        "AXIOMFORGE_DB_PATH=",
        "AXIOMFORGE_LLM_RATE_LIMIT_RPM=",
        "AXIOMFORGE_DECIDE_RATE_LIMIT_RPM=",
        "AXIOMFORGE_TRUST_PROXY=",
    ):
        assert var_name in env_ex
    # Confirm zero real token prefixes exist in committed config templates
    for text in (dockerfile, render_yaml, fly_toml, env_ex):
        assert "AIza" not in text
        assert "gsk_" not in text
