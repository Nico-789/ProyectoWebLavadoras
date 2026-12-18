from domain.enum.estadosolicitud import EstadoSolicitud
from domain.entities.solicitud import Solicitud
import pytest
from datetime import date, time


@pytest.fixture
def solicitud():
    solicitud = Solicitud(
        id=1,
        id_electrodomestico=1,
        id_tipo_servicio=1,
        problema="No centrifuga",
        fecha_solicitada=date.today(),
        hora_solicitada=time(10, 0),
        fecha=date.today(),
        hora_inicial=time(8, 0)
    )
    return solicitud

@pytest.fixture
def datos_solicitud_valida():
    return {
        "id": 1,
        "id_electrodomestico": 1,
        "id_tipo_servicio": 1,
        "problema": "No centrifuga",
        "fecha_solicitada": date.today(),
        "hora_solicitada": time(10, 0),
        "fecha": date.today(),
        "hora_inicial": time(8, 0),
    }


def test_solicitud_se_crea_como_enviada(solicitud):
    assert solicitud.estado == EstadoSolicitud.ENVIADA


def test_solicitud_poner_en_revision(solicitud):
    solicitud.poner_en_revision()
    assert solicitud.estado == EstadoSolicitud.EN_REVISION


def test_solicitud_rechazar(solicitud):
    solicitud.poner_en_revision()
    solicitud.rechazar()
    assert solicitud.estado == EstadoSolicitud.RECHAZADA


def test_solicitud_convertir_en_servicio(solicitud):
    solicitud.poner_en_revision()
    solicitud.convertir_en_servicio()
    assert solicitud.estado == EstadoSolicitud.CONVERTIDA_EN_SERVICIO


@pytest.mark.parametrize(
    "pasos_previos, accion_invalida",
    [
        pytest.param(
            [],
            "convertir_en_servicio",
            id="no_se_puede_convertir_una_solicitud_enviada",
        ),
        pytest.param(
            ["poner_en_revision", "rechazar"],
            "rechazar",
            id="rechazar_dos_veces_lanza_error",
        ),
        pytest.param(
            ["poner_en_revision", "rechazar"],
            "convertir_en_servicio",
            id="no_se_puede_convertir_una_solicitud_ya_rechazada",
        ),
    ],
)
def test_transiciones_invalidas_lanzan_value_error(solicitud, pasos_previos, accion_invalida):
    for paso in pasos_previos:
        getattr(solicitud, paso)()

    with pytest.raises(ValueError):
        getattr(solicitud, accion_invalida)()

def test_convertir_en_servicio_retorna_self(solicitud):
    solicitud.poner_en_revision()
    resutado=solicitud.convertir_en_servicio()
    assert resutado is not None
    assert resutado is solicitud

def test_solicitud_con_hora_inicial_antes_de_las_7_lanza_value_error(datos_solicitud_valida):
    datos_solicitud_valida["hora_inicial"] = time(6, 59)

    with pytest.raises(ValueError, match="solo se puede agendar entre las 7 am y las 3 pm"):
        Solicitud(**datos_solicitud_valida)

def test_solicitud_con_hora_inicial_despues_de_las_3_lanza_value_error(datos_solicitud_valida):
    datos_solicitud_valida["hora_inicial"] = time(15, 1)

    with pytest.raises(ValueError, match="solo se puede agendar entre las 7 am y las 3 pm"):
        Solicitud(**datos_solicitud_valida)

@pytest.mark.parametrize("hora_inicial", [time(7, 0), time(15, 0)], ids=["hora_7_en_punto","hora_15_en_punto"])
def test_solicitud_con_hora_inicial_en_el_borde_del_horario_se_crea(datos_solicitud_valida, hora_inicial):
    datos_solicitud_valida["hora_inicial"] = hora_inicial
    res=Solicitud(**datos_solicitud_valida)
    assert hora_inicial == res.hora_inicial

def test_solicitud_sin_hora_final_calcula_hora_final_sumando_60_minutos(datos_solicitud_valida):
    solicitud_creada = Solicitud(**datos_solicitud_valida)

    assert solicitud_creada.hora_final == time(9, 0)


    