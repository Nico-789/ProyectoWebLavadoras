import pytest
from fastapi.testclient import TestClient
from itsdangerous import URLSafeTimedSerializer
from infrastructure.repositories.in_memory_solicitud_repository import InMemorySolicitudRepository
from infrastructure.repositories.in_memory_servicio_repository import InMemoryServicioRepository
from itsdangerous import TimestampSigner
from datetime import date, timedelta
from presentation.api.main import (
    app,
    obtener_serializador,
    obtener_repo_solicitudes,
    obtener_repo_servicios,
)
CLAVE_DE_PRUEBA = "clave-de-prueba"

@pytest.fixture
def cliente_sin_sesion():
    app.dependency_overrides[obtener_serializador] = lambda: URLSafeTimedSerializer(CLAVE_DE_PRUEBA)
    app.dependency_overrides[obtener_repo_solicitudes] = lambda: InMemorySolicitudRepository()
    app.dependency_overrides[obtener_repo_servicios] = lambda: InMemoryServicioRepository()
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_listar_solicitudes_sin_sesion_responde_401(cliente_sin_sesion):
    respuesta = cliente_sin_sesion.get("/solicitudes")

    assert respuesta.status_code == 401

def test_rechazar_solicitud_sin_sesion_responde_401(cliente_sin_sesion):
    respuesta = cliente_sin_sesion.post("/solicitudes/1/rechazar")

    assert respuesta.status_code == 401

def test_convertir_solicitud_sin_sesion_responde_401(cliente_sin_sesion):
    respuesta = cliente_sin_sesion.post("/solicitudes/1/convertir")

    assert respuesta.status_code == 401

@pytest.mark.parametrize(
    "ruta",
    [
        "/servicios/1/proximo-a-iniciar",
        "/servicios/1/iniciar",
        "/servicios/1/finalizar",
    ],
    ids=["proximo_a_iniciar", "iniciar", "finalizar"],
)
def test_transicion_de_servicio_sin_sesion_responde_401(cliente_sin_sesion, ruta):
    respuesta = cliente_sin_sesion.post(ruta)

    assert respuesta.status_code == 401

def test_mostrar_citas_hoy_sin_sesion_responde_401(cliente_sin_sesion):
    respuesta = cliente_sin_sesion.get("/servicios/hoy")

    assert respuesta.status_code == 401

def test_listar_solicitudes_con_cookie_invalida_responde_401(cliente_sin_sesion):
    cliente_sin_sesion.cookies.set("session", "basura")

    respuesta = cliente_sin_sesion.get("/solicitudes")

    assert respuesta.status_code == 401

import time
from presentation.configuration import DURACION_SESION_SEGUNDOS

def test_listar_solicitudes_con_cookie_vencida_responde_401(cliente_sin_sesion, monkeypatch):
    hora_real = time.time()
    monkeypatch.setattr("itsdangerous.timed.time.time", lambda: hora_real - DURACION_SESION_SEGUNDOS - 10)
    cookie_vieja = URLSafeTimedSerializer(CLAVE_DE_PRUEBA).dumps("papa")
    monkeypatch.undo()
    cliente_sin_sesion.cookies.set("session", cookie_vieja)

    respuesta = cliente_sin_sesion.get("/solicitudes")

    assert respuesta.status_code == 401

def test_health_sin_sesion_responde_200(cliente_sin_sesion):
    respuesta = cliente_sin_sesion.get("/health")

    assert respuesta.status_code == 200


def test_crear_solicitud_sin_sesion_responde_201(cliente_sin_sesion):
    cuerpo = {
        "tipo_electrodomestico": "lavadora",
        "tipo_servicio": "reparacion",
        "problema": "No centrifuga",
        "fecha": (date.today() + timedelta(days=1)).isoformat(),
        "hora_inicial": "08:00:00",
        "nombre_cliente": "Ana Pérez",
        "telefono_cliente": "3001234567",
        "acepta_datos": True
    }

    respuesta = cliente_sin_sesion.post("/solicitudes", json=cuerpo)

    assert respuesta.status_code == 201
    