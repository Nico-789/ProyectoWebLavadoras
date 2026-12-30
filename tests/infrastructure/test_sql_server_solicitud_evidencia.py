from datetime import date, datetime, time
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from domain.entities.solicitud import Solicitud
from infrastructure.repositories.sql_server_solicitud_repository import SqlServerSolicitudRepository

ACEPTADA = datetime(2027, 1, 10, 10, 0)


@pytest.fixture
def repo():
    return SqlServerSolicitudRepository("cadena-de-prueba")


@pytest.fixture
def conexion(monkeypatch):
    conexion = MagicMock()
    conexion.execute.return_value.fetchone.return_value = [1]
    monkeypatch.setattr(
        "infrastructure.repositories.sql_server_solicitud_repository.pyodbc.connect",
        lambda cadena: conexion,
    )
    return conexion


def test_guardar_solicitud_con_autorizacion_envia_fecha_y_version(repo, conexion):
    solicitud = Solicitud(
        id=None,
        id_electrodomestico=None,
        id_tipo_servicio=None,
        problema="La lavadora no centrifuga",
        fecha_solicitada=date(2027, 1, 10),
        hora_solicitada=time(10, 0),
        fecha=date(2027, 1, 12),
        hora_inicial=time(9, 0),
        fecha_autorizacion_datos=ACEPTADA,
        version_aviso="1.0",
    )

    repo.guardar(solicitud)

    valores = conexion.execute.call_args.args[1]
    assert ACEPTADA in valores and "1.0" in valores


def test_leer_fila_de_solicitud_con_autorizacion_recupera_fecha_y_version(repo):
    fila = SimpleNamespace(
        id=1,
        id_electrodomestico=None,
        id_tipo_servicio=None,
        tipo_electrodomestico=None,
        tipo_servicio=None,
        problema="La lavadora no centrifuga",
        fecha_solicitada=date(2027, 1, 10),
        hora_solicitada=time(10, 0),
        fecha=date(2027, 1, 12),
        hora_inicial=time(9, 0),
        hora_final=time(10, 0),
        estado="ENVIADA",
        nombre_cliente="Ana Pérez",
        telefono_cliente="3001234567",
        fecha_autorizacion_datos=ACEPTADA,
        version_aviso="1.0",
    )

    solicitud = repo._fila_a_solicitud(fila)

    assert (solicitud.fecha_autorizacion_datos, solicitud.version_aviso) == (ACEPTADA, "1.0")