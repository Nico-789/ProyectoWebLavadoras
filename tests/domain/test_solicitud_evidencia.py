from datetime import date, datetime, time, timezone

import pytest

from domain.entities.solicitud import Solicitud
from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico


@pytest.fixture
def solicitud_nueva():
    return Solicitud.nueva(
        id=None,
        id_electrodomestico=None,
        id_tipo_servicio=None,
        ahora=datetime(2027, 1, 10, 15, 0, tzinfo=timezone.utc),
        fecha=date(2027, 1, 12),
        hora_inicial=time(9, 0),
        problema="La lavadora no centrifuga",
        nombre_cliente="Ana Pérez",
        telefono_cliente="3001234567",
        tipo_electrodomestico=TipoElectrodomestico.LAVADORA,
        tipo_servicio=CategoriaServicio.REPARACION,
        acepta_datos=True,
    )


def test_nueva_solicitud_con_autorizacion_guarda_la_fecha_en_hora_de_bogota(solicitud_nueva):
    assert solicitud_nueva.fecha_autorizacion_datos == datetime(2027, 1, 10, 10, 0)


def test_nueva_solicitud_con_autorizacion_guarda_la_version_del_aviso(solicitud_nueva):
    assert solicitud_nueva.version_aviso == "1.0"