from datetime import date, time
from types import SimpleNamespace

import pytest

from presentation.api.main import a_respuesta


@pytest.fixture
def solicitud():
    return SimpleNamespace(
        id=1, id_electrodomestico=2, id_tipo_servicio=3, problema="No enciende",
        fecha_solicitada=date(2026, 12, 27), hora_solicitada=time(9, 0),
        fecha=date(2026, 12, 28), hora_inicial=time(10, 0), hora_final=time(11, 0),
        estado=SimpleNamespace(name="ENVIADA"),
        nombre_cliente="Ana", telefono_cliente="3001234567",
        tipo_electrodomestico=None, tipo_servicio=None,
    )


def test_a_respuesta_con_datos_de_cliente_los_incluye(solicitud):
    respuesta = a_respuesta(solicitud).model_dump()

    assert (respuesta.get("nombre_cliente"), respuesta.get("telefono_cliente")) == ("Ana", "3001234567")


def test_a_respuesta_sin_datos_de_cliente_devuelve_none(solicitud):
    solicitud.nombre_cliente = None
    solicitud.telefono_cliente = None

    respuesta = a_respuesta(solicitud).model_dump()

    assert "nombre_cliente" in respuesta and respuesta["nombre_cliente"] is None