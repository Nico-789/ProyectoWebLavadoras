import re
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico
from domain.enum.estadosolicitud import EstadoSolicitud
from domain.exceptions import DatoSolicitudInvalido

ZONA_COLOMBIA = ZoneInfo("America/Bogota")
VERSION_AVISO = "1.0"


def _validar_texto(campo, etiqueta, valor, minimo, maximo):
    texto = (valor or "").strip()
    if not texto:
        raise DatoSolicitudInvalido(campo, f"{etiqueta} no puede estar vacío")
    longitud = len(texto.encode("utf-16-le")) // 2  # como cuenta NVARCHAR
    if not minimo <= longitud <= maximo:
        raise DatoSolicitudInvalido(
            campo, f"{etiqueta} debe tener entre {minimo} y {maximo} caracteres"
        )
    return texto


def _validar_agenda(fecha, hora_inicial, ahora_local):
    if hora_inicial.tzinfo is not None:
        raise DatoSolicitudInvalido("hora_inicial", "La hora no debe incluir zona horaria")
    if fecha < ahora_local.date():
        raise DatoSolicitudInvalido("fecha", "La fecha no puede ser anterior a hoy")
    if fecha == ahora_local.date() and hora_inicial <= ahora_local.time():
        raise DatoSolicitudInvalido("hora_inicial", "La hora debe ser posterior a la actual")


class Solicitud:
    DURACION_ESTIMADA_MINUTOS = 60

    def __init__(self, id, id_electrodomestico, id_tipo_servicio, problema,
                 fecha_solicitada, hora_solicitada, fecha, hora_inicial,
                 estado=EstadoSolicitud.ENVIADA, nombre_cliente=None,
                 telefono_cliente=None, tipo_electrodomestico=None,
                 tipo_servicio=None, fecha_autorizacion_datos=None,
                 version_aviso=None):
        if not (time(7, 0) <= hora_inicial <= time(15, 0)):
            raise DatoSolicitudInvalido(
                "hora_inicial",
                "horario de agendamiento no permitido, "
                "solo se puede agendar entre las 7 am y las 3 pm",
            )
        self.id = id
        self.id_electrodomestico = id_electrodomestico
        self.id_tipo_servicio = id_tipo_servicio
        self.problema = problema
        self.fecha_solicitada = fecha_solicitada
        self.hora_solicitada = hora_solicitada
        self.fecha = fecha
        self.hora_inicial = hora_inicial
        self.hora_final = (
            datetime.combine(date.min, hora_inicial)
            + timedelta(minutes=self.DURACION_ESTIMADA_MINUTOS)
        ).time()
        self.estado = estado
        self.nombre_cliente = nombre_cliente
        self.telefono_cliente = telefono_cliente
        self.tipo_electrodomestico = tipo_electrodomestico
        self.tipo_servicio = tipo_servicio
        self.fecha_autorizacion_datos = fecha_autorizacion_datos
        self.version_aviso = version_aviso

    @classmethod
    def nueva(cls, *, ahora, fecha, hora_inicial, problema,
              nombre_cliente, telefono_cliente,
              tipo_electrodomestico, tipo_servicio, acepta_datos, **datos):
        if not isinstance(tipo_electrodomestico, TipoElectrodomestico):
            raise DatoSolicitudInvalido(
                "tipo_electrodomestico", "Selecciona un electrodoméstico válido"
            )
        if not isinstance(tipo_servicio, CategoriaServicio):
            raise DatoSolicitudInvalido(
                "tipo_servicio", "Selecciona un tipo de servicio válido"
            )
        problema = _validar_texto("problema", "El problema", problema, 10, 500)
        nombre = _validar_texto(
            "nombre_cliente", "El nombre del cliente", nombre_cliente, 2, 200
        )

        telefono = re.sub(r"[ -]", "", (telefono_cliente or "").strip())
        if not telefono:
            raise DatoSolicitudInvalido(
                "telefono_cliente", "El teléfono del cliente no puede estar vacío"
            )
        if not re.fullmatch(r"(\+57)?3[0-9]{9}", telefono):
            raise DatoSolicitudInvalido(
                "telefono_cliente", "El teléfono debe ser un celular colombiano válido"
            )

        ahora_local = ahora.astimezone(ZONA_COLOMBIA)
        _validar_agenda(fecha, hora_inicial, ahora_local)

        if acepta_datos is not True:
            raise DatoSolicitudInvalido(
                "acepta_datos",
                "Debes autorizar el tratamiento de tus datos para enviar la solicitud",
            )

        return cls(
            tipo_electrodomestico=tipo_electrodomestico,
            tipo_servicio=tipo_servicio,
            problema=problema,
            nombre_cliente=nombre,
            telefono_cliente=telefono[-10:],
            fecha=fecha,
            hora_inicial=hora_inicial,
            fecha_solicitada=ahora_local.date(),
            hora_solicitada=ahora_local.time(),
            fecha_autorizacion_datos=ahora_local.replace(tzinfo=None),
            version_aviso=VERSION_AVISO,
            **datos,
        )

    def poner_en_revision(self):
        if self.estado != EstadoSolicitud.ENVIADA:
            raise ValueError(
                "Solo se puede poner en revisión una solicitud que está enviada."
            )
        self.estado = EstadoSolicitud.EN_REVISION

    def rechazar(self):
        if self.estado != EstadoSolicitud.EN_REVISION:
            raise ValueError(
                "Solo se puede rechazar una solicitud que está en revisión."
            )
        self.estado = EstadoSolicitud.RECHAZADA

    def convertir_en_servicio(self):
        if self.estado != EstadoSolicitud.EN_REVISION:
            raise ValueError(
                "Solo se puede convertir en servicio una solicitud que está en revisión."
            )
        self.estado = EstadoSolicitud.CONVERTIDA_EN_SERVICIO
        return self