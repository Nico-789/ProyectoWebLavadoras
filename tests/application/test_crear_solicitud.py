from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import pytest

from application.dto.solicitud_dto import SolicitudDTO
from application.use_cases.crear_solicitud import CrearSolicitud
from domain.enum.estadosolicitud import EstadoSolicitud
from infrastructure.repositories.in_memory_solicitud_repository import InMemorySolicitudRepository
from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico


@pytest.fixture
def repo():
    return InMemorySolicitudRepository()


@pytest.fixture
def crear_solicitud(repo):
    ahora = datetime(2026, 1, 5, 10, 0, tzinfo=ZoneInfo("America/Bogota"))
    return CrearSolicitud(repo, lambda: ahora)


def dto(**cambios):
    datos = dict(
        id=1,
        tipo_electrodomestico=TipoElectrodomestico.LAVADORA,
        tipo_servicio=CategoriaServicio.REPARACION,
        problema="No centrifuga",
        fecha=date(2026, 1, 6),
        hora_inicial=time(8, 0),
        nombre_cliente="Ana Pérez",
        telefono_cliente="3001234567",
        acepta_datos=True,
    )
    return SolicitudDTO(**{**datos, **cambios})


def test_crear_solicitud_con_datos_validos_la_guarda_como_enviada(crear_solicitud, repo):
    crear_solicitud.ejecutar(dto())
    assert repo.obtener_por_id(1).estado == EstadoSolicitud.ENVIADA


def test_crear_solicitud_con_telefono_invalido_lanza_value_error(crear_solicitud):
    with pytest.raises(ValueError, match="celular colombiano"):
        crear_solicitud.ejecutar(dto(telefono_cliente="123"))