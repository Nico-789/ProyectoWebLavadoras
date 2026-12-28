from domain.enum.estadosolicitud import EstadoSolicitud
from domain.entities.solicitud import Solicitud
import pytest
from datetime import date, time
from domain.exceptions import DatoSolicitudInvalido
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo
from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico

AHORA = datetime(2026, 1, 5, 10, 0, tzinfo=ZoneInfo("America/Bogota"))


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

def crear(**cambios):
    datos = dict(id=None, id_electrodomestico=1, id_tipo_servicio=1, problema="No centrifuga",
                 tipo_electrodomestico=TipoElectrodomestico.LAVADORA, tipo_servicio=CategoriaServicio.REPARACION,  # nueva
                 ahora=AHORA, fecha=date(2026, 1, 6), hora_inicial=time(8, 0),
                 nombre_cliente="Ana Pérez", telefono_cliente="3001234567")
    return Solicitud.nueva(**{**datos, **cambios})


@pytest.mark.parametrize("telefono", ["3001234567", "300 123-4567", "+57 300 123 4567", " +573001234567 "])
def test_nueva_solicitud_con_telefono_valido_lo_guarda_normalizado(telefono):
    assert crear(telefono_cliente=telefono).telefono_cliente == "3001234567"

def test_nueva_solicitud_con_nombre_con_espacios_lo_guarda_recortado():
    assert crear(nombre_cliente="  Ana  ").nombre_cliente == "Ana"

def test_nueva_solicitud_con_datos_validos_calcula_hora_final_a_60_minutos():
    assert crear().hora_final == time(9, 0)

@pytest.mark.parametrize("campo, valor, mensaje", [
    ("nombre_cliente", "   ", "nombre del cliente no puede estar vacío"),
    ("telefono_cliente", "  ", "teléfono del cliente no puede estar vacío"),
    ("telefono_cliente", "6011234567", "celular colombiano"),
    ("telefono_cliente", "300123456", "celular colombiano"),
    ("telefono_cliente", "+1 3001234567", "celular colombiano"),
])
def test_nueva_solicitud_con_dato_invalido_lanza_error(campo, valor, mensaje):
    with pytest.raises(DatoSolicitudInvalido, match=mensaje) as error:
        crear(**{campo: valor})
    assert error.value.campo == campo

@pytest.mark.parametrize("campo, valor, mensaje", [
    ("problema", "", "problema no puede estar vacío"),
    ("problema", "   ", "problema no puede estar vacío"),
    ("problema", "a" * 9, "entre 10 y 500"),
    ("problema", "a" * 501, "entre 10 y 500"),
    ("problema", "😀" * 251, "entre 10 y 500"),
    ("nombre_cliente", "a", "entre 2 y 200"),
    ("nombre_cliente", "a" * 201, "entre 2 y 200"),
])
def test_nueva_solicitud_con_longitud_invalida_lanza_error(campo, valor, mensaje):
    with pytest.raises(DatoSolicitudInvalido, match=mensaje) as error:
        crear(**{campo: valor})
    assert error.value.campo == campo


@pytest.mark.parametrize("campo, valor", [
    ("problema", "a" * 10),
    ("problema", "a" * 500),
    ("nombre_cliente", "a" * 2),
    ("nombre_cliente", "a" * 200),
])
def test_nueva_solicitud_con_longitud_en_el_limite_guarda_el_texto(campo, valor):
    assert getattr(crear(**{campo: valor}), campo) == valor

def crear(**cambios):
    datos = dict(id=None, id_electrodomestico=1, id_tipo_servicio=1, problema="No centrifuga",
                 ahora=AHORA, fecha=date(2026, 1, 6), hora_inicial=time(8, 0),
                 nombre_cliente="Ana Pérez", telefono_cliente="3001234567",
                 tipo_electrodomestico=TipoElectrodomestico.LAVADORA,
                 tipo_servicio=CategoriaServicio.REPARACION)
    return Solicitud.nueva(**{**datos, **cambios})


@pytest.mark.parametrize("fecha, hora, campo, mensaje", [
    (date(2026, 1, 4), time(11, 0), "fecha", "anterior a hoy"),
    (date(2026, 1, 5), time(9, 59), "hora_inicial", "posterior a la actual"),
    (date(2026, 1, 5), time(10, 0), "hora_inicial", "posterior a la actual"),
    (date(2026, 1, 6), time(8, 0, tzinfo=timezone.utc), "hora_inicial", "zona horaria"),
])
def test_nueva_solicitud_con_fecha_u_hora_invalida_lanza_error(fecha, hora, campo, mensaje):
    with pytest.raises(DatoSolicitudInvalido, match=mensaje) as error:
        crear(fecha=fecha, hora_inicial=hora)
    assert error.value.campo == campo


@pytest.mark.parametrize("fecha, hora", [
    (date(2026, 1, 5), time(10, 1)),
    (date(2026, 1, 6), time(8, 0)),
])
def test_nueva_solicitud_con_fecha_y_hora_futuras_se_crea(fecha, hora):
    assert crear(fecha=fecha, hora_inicial=hora).fecha == fecha


def test_nueva_solicitud_con_reloj_en_utc_compara_con_la_hora_de_bogota():
    ahora = datetime(2026, 1, 5, 15, 0, tzinfo=timezone.utc)  # 10:00 en Bogotá
    assert crear(ahora=ahora, fecha=date(2026, 1, 5), hora_inicial=time(11, 0))


@pytest.mark.parametrize("ahora, mensaje", [
    (datetime(2026, 1, 6, 4, 59, tzinfo=timezone.utc), "posterior a la actual"),
    (datetime(2026, 1, 6, 5, 0, tzinfo=timezone.utc), "anterior a hoy"),
])
def test_nueva_solicitud_en_el_cambio_de_dia_usa_la_fecha_de_bogota(ahora, mensaje):
    with pytest.raises(DatoSolicitudInvalido, match=mensaje):
        crear(ahora=ahora, fecha=date(2026, 1, 5))


def test_nueva_solicitud_con_reloj_en_utc_guarda_fecha_y_hora_de_bogota():
    solicitud = crear(ahora=datetime(2026, 1, 6, 3, 0, tzinfo=timezone.utc))
    assert (solicitud.fecha_solicitada, solicitud.hora_solicitada) == (date(2026, 1, 5), time(22, 0))