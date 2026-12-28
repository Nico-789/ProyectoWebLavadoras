import pytest
from fastapi.testclient import TestClient

from presentation.api.main import app


@pytest.fixture
def cliente_web():
    # No necesita repositorios ni login: la página es pública y estática.
    return TestClient(app)


def test_pagina_solicitar_responde_como_html(cliente_web):
    respuesta = cliente_web.get("/solicitar")

    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"].startswith("text/html")


@pytest.mark.parametrize("archivo", ["solicitar.html", "solicitar.js", "estilos.css"])
def test_archivos_estaticos_responden_200(cliente_web, archivo):
    respuesta = cliente_web.get(f"/static/{archivo}")

    assert respuesta.status_code == 200