import os
import pytest
import pyodbc
from datetime import date, time
from dotenv import load_dotenv
from domain.entities.solicitud import Solicitud
from domain.enum.estadosolicitud import EstadoSolicitud
from infrastructure.repositories.sql_server_solicitud_repository import SqlServerSolicitudRepository

load_dotenv()
CONNECTION_STRING = os.getenv("TEST_DB_CONNECTION_STRING")


def crear_solicitud(id=None, problema="No centrifuga", estado=EstadoSolicitud.ENVIADA, hora_solicitada=time(10, 0)):
    return Solicitud(
        id=id,
        id_electrodomestico=1,
        id_tipo_servicio=1,
        problema=problema,
        fecha_solicitada=date.today(),
        hora_solicitada=hora_solicitada,
        fecha=date.today(),
        hora_inicial=time(8, 0),    
        estado=estado,
        nombre_cliente="Ana Pérez",
        telefono_cliente="3001234567",
    )


@pytest.fixture
def repo():
    with pyodbc.connect(CONNECTION_STRING) as conexion:
        conexion.execute("DELETE FROM Solicitud")
    return SqlServerSolicitudRepository(CONNECTION_STRING)


def test_guardar_asigna_id_y_obtener_por_id_la_recupera(repo):
    solicitud = crear_solicitud()

    repo.guardar(solicitud)
    encontrada = repo.obtener_por_id(solicitud.id)

    assert solicitud.id is not None
    assert encontrada is not None
    assert encontrada.problema == "No centrifuga"
    assert encontrada.estado == EstadoSolicitud.ENVIADA

def test_guardar_actualiza_el_estado_si_la_solicitud_ya_tiene_id(repo):
    solicitud = crear_solicitud()
    repo.guardar(solicitud)
    solicitud.poner_en_revision()
    repo.guardar(solicitud)

    encontrada = repo.obtener_por_id(solicitud.id)

    assert encontrada.estado == EstadoSolicitud.EN_REVISION
    assert encontrada is not None

def test_listar_por_estado_devuelve_solo_las_solicitudes_de_ese_estado(repo):
    enviada = crear_solicitud(problema="No enfria", estado=EstadoSolicitud.ENVIADA)
    rechazada = crear_solicitud(problema="No prende", estado=EstadoSolicitud.RECHAZADA)
    repo.guardar(enviada)
    repo.guardar(rechazada)

    resultado = repo.listar_por_estado(EstadoSolicitud.ENVIADA)

    assert len(resultado) == 1
    assert resultado[0].problema == "No enfria"

def test_listar_todas_devuelve_las_solicitudes_ordenadas_por_hora_solicitada(repo):
    tarde = crear_solicitud(problema="No enfria", hora_solicitada=time(11, 0))
    temprano = crear_solicitud(problema="No prende", hora_solicitada=time(9, 0))
    repo.guardar(tarde)
    repo.guardar(temprano)

    resultado = repo.listar_todas()

    assert len(resultado) == 2
    assert resultado[0].problema == "No prende"
    assert resultado[1].problema == "No enfria"

def test_eliminar_borra_la_solicitud_y_devuelve_true(repo):
    solicitud = crear_solicitud()
    repo.guardar(solicitud)

    resultado = repo.eliminar(solicitud.id)

    assert resultado is True
    assert repo.obtener_por_id(solicitud.id) is None


def test_eliminar_devuelve_false_si_el_id_no_existe(repo):
    resultado = repo.eliminar(9999)

    assert resultado is False

def test_guardar_solicitud_nueva_persiste_los_datos_del_cliente(repo):
    solicitud = crear_solicitud()

    repo.guardar(solicitud)
    encontrada = repo.obtener_por_id(solicitud.id)

    assert (encontrada.nombre_cliente, encontrada.telefono_cliente) == ("Ana Pérez", "3001234567")


def test_guardar_solicitud_existente_actualiza_los_datos_del_cliente(repo):
    solicitud = crear_solicitud()
    repo.guardar(solicitud)
    solicitud.nombre_cliente = "Luis Gómez"
    solicitud.telefono_cliente = "3109876543"

    repo.guardar(solicitud)
    encontrada = repo.obtener_por_id(solicitud.id)

    assert (encontrada.nombre_cliente, encontrada.telefono_cliente) == ("Luis Gómez", "3109876543")


def test_obtener_solicitud_sin_datos_del_cliente_devuelve_none(repo):
    solicitud = crear_solicitud()
    solicitud.nombre_cliente = None
    solicitud.telefono_cliente = None
    repo.guardar(solicitud)

    encontrada = repo.obtener_por_id(solicitud.id)

    assert (encontrada.nombre_cliente, encontrada.telefono_cliente) == (None, None)