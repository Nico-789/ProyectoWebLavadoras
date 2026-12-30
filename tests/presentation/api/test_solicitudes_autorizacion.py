from datetime import date, datetime, time, timezone
from time import monotonic

import pytest
from fastapi.testclient import TestClient

from presentation.api.main import app, obtener_limitador_solicitudes, obtener_reloj, obtener_repo_solicitudes
from application.dto.solicitud_dto import SolicitudDTO
from application.use_cases.crear_solicitud import CrearSolicitud
from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico
from domain.exceptions import DatoSolicitudInvalido
from infrastructure.security.limitador_envios_en_memoria import LimitadorEnviosEnMemoria
from tests.application.fakes import RepositorioSolicitudesFalso

AHORA = datetime(2027, 1, 10, 15, 0, tzinfo=timezone.utc)
MENSAJE = "Debes autorizar el tratamiento de tus datos para enviar la solicitud"
ERROR = {"campo": "acepta_datos", "mensaje": MENSAJE}


@pytest.fixture
def repo():
    return RepositorioSolicitudesFalso()


@pytest.fixture
def cliente(repo):
    limitador = LimitadorEnviosEnMemoria(limite=1, espera=3600, reloj=monotonic)
    app.dependency_overrides[obtener_repo_solicitudes] = lambda: repo
    app.dependency_overrides[obtener_reloj] = lambda: lambda: AHORA
    app.dependency_overrides[obtener_limitador_solicitudes] = lambda: limitador
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def datos():
    return {
        "tipo_electrodomestico": "lavadora",
        "tipo_servicio": "reparacion",
        "problema": "La lavadora no centrifuga",
        "fecha": "2027-01-12",
        "hora_inicial": "09:00",
        "nombre_cliente": "Ana Pérez",
        "telefono_cliente": "3001234567",
    }


def test_crear_solicitud_sin_acepta_datos_responde_422(cliente, datos):
    respuesta = cliente.post("/solicitudes", json=datos)

    assert respuesta.status_code == 422
    assert respuesta.json()["detail"] == ERROR


def test_crear_solicitud_con_acepta_datos_falso_responde_422(cliente, datos):
    respuesta = cliente.post("/solicitudes", json={**datos, "acepta_datos": False})

    assert respuesta.status_code == 422
    assert respuesta.json()["detail"] == ERROR


def test_crear_solicitud_con_acepta_datos_verdadero_guarda_la_solicitud(cliente, datos, repo):
    cliente.post("/solicitudes", json={**datos, "acepta_datos": True})

    assert len(repo.guardadas) == 1


def test_crear_solicitud_tras_rechazo_por_autorizacion_no_consume_el_limite(cliente, datos):
    cliente.post("/solicitudes", json=datos)

    respuesta = cliente.post("/solicitudes", json={**datos, "acepta_datos": True})

    assert respuesta.status_code == 201


def test_crear_solicitud_con_honeypot_sin_autorizacion_no_guarda(cliente, datos, repo):
    respuesta = cliente.post("/solicitudes", json={**datos, "referencia_extra": "bot"})

    assert respuesta.status_code == 201
    assert repo.guardadas == []


def test_crear_solicitud_sin_autorizacion_lanza_dato_invalido(repo):
    dto = SolicitudDTO(
        id=None,
        tipo_electrodomestico=TipoElectrodomestico("lavadora"),
        tipo_servicio=CategoriaServicio("reparacion"),
        problema="La lavadora no centrifuga",
        fecha=date(2027, 1, 12),
        hora_inicial=time(9, 0),
        nombre_cliente="Ana Pérez",
        telefono_cliente="3001234567",
    )

    with pytest.raises(DatoSolicitudInvalido, match=MENSAJE):
        CrearSolicitud(repo, lambda: AHORA).ejecutar(dto)


def test_pagina_privacidad_responde_html(cliente):
    respuesta = cliente.get("/privacidad")

    assert respuesta.status_code == 200
    assert "text/html" in respuesta.headers["content-type"]