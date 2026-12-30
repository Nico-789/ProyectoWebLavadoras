from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from presentation.api.main import app, obtener_reloj, obtener_repo_solicitudes


@pytest.fixture
def repo():
    repo = MagicMock()
    repo.guardar.side_effect = lambda s: setattr(s, "id", 1)
    return repo


@pytest.fixture
def cliente(repo):
    app.dependency_overrides[obtener_repo_solicitudes] = lambda: repo
    app.dependency_overrides[obtener_reloj] = lambda: lambda: datetime(2026, 12, 27, 12, tzinfo=timezone.utc)
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def datos():
    return {
        "tipo_electrodomestico": "lavadora", "tipo_servicio": "reparacion",
        "problema": "No enciende desde ayer", "fecha": "2026-12-28", "hora_inicial": "10:00",
        "nombre_cliente": "Ana", "telefono_cliente": "3001234567",
        "acepta_datos": True,
    }


def test_crear_solicitud_con_tipos_validos_devuelve_los_tipos(cliente, datos):
    cuerpo = cliente.post("/solicitudes", json=datos).json()

    assert (cuerpo["tipo_electrodomestico"], cuerpo["tipo_servicio"]) == ("lavadora", "reparacion")


@pytest.mark.parametrize("campo", ["tipo_electrodomestico", "tipo_servicio"])
@pytest.mark.parametrize("valor", [None, "", "otro"])
def test_crear_solicitud_con_tipo_invalido_responde_422_con_el_campo(cliente, datos, campo, valor):
    datos[campo] = valor

    respuesta = cliente.post("/solicitudes", json=datos)

    assert (respuesta.status_code, respuesta.json()["detail"][0]["loc"][-1]) == (422, campo)


@pytest.mark.parametrize("campo", ["tipo_electrodomestico", "tipo_servicio"])
def test_crear_solicitud_sin_tipo_responde_422_con_el_campo(cliente, datos, campo):
    del datos[campo]

    respuesta = cliente.post("/solicitudes", json=datos)

    assert (respuesta.status_code, respuesta.json()["detail"][0]["loc"][-1]) == (422, campo)