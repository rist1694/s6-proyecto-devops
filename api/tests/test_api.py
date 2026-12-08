"""Pruebas básicas de la API del catálogo de documentos."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from app import app  # noqa: E402


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_health_responde_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    cuerpo = r.get_json()
    assert cuerpo["status"] == "ok"
    assert cuerpo["service"] == "api"


def test_documentos_devuelve_catalogo(client):
    r = client.get("/api/documentos")
    assert r.status_code == 200
    cuerpo = r.get_json()
    assert cuerpo["total"] == len(cuerpo["documentos"]) > 0
    for doc in cuerpo["documentos"]:
        for campo in ("id", "titulo", "categoria", "version", "estado"):
            assert campo in doc


def test_documentos_filtra_por_categoria(client):
    r = client.get("/api/documentos?categoria=ti")
    assert r.status_code == 200
    docs = r.get_json()["documentos"]
    assert docs and all(d["categoria"] == "ti" for d in docs)


def test_categoria_inexistente_devuelve_404(client):
    r = client.get("/api/documentos?categoria=no-existe")
    assert r.status_code == 404


def test_categorias(client):
    r = client.get("/api/categorias")
    assert r.status_code == 200
    assert r.get_json()["total"] >= 1
