import os
from dotenv import load_dotenv
from pydantic import BaseModel
from application.dto.solicitud_dto import SolicitudDTO
from application.use_cases.crear_solicitud import CrearSolicitud
from application.use_cases.listar_solicitudes import ListarSolicitudes
from infrastructure.repositories.sql_server_solicitud_repository import SqlServerSolicitudRepository
from application.exceptions import SolicitudNoEncontrada
from application.use_cases.rechazar_solicitud import RechazarSolicitud
from application.use_cases.convertir_solicitud_en_servicio import ConvertirSolicitudEnServicio
from infrastructure.repositories.sql_server_servicio_repository import SqlServerServicioRepository
from application.exceptions import ServicioNoEncontrado
from application.use_cases.finalizar_servicio import FinalizarServicio
from application.use_cases.iniciar_servicio import IniciarServicio
from application.use_cases.marcar_servicio_proximo_a_iniciar import MarcarServicioProximoAIniciar
from application.use_cases.mostrar_citas_hoy import MostrarCitasHoy
from infrastructure.repositories.sql_server_usuario_repository import SqlServerUsuarioRepository
from infrastructure.security.argon2hasheador import Argon2Hasheador
from application.use_cases.iniciar_sesion import IniciarSesion
from application.exceptions import CredencialesInvalidas
from itsdangerous import URLSafeTimedSerializer
from presentation.configuration import DURACION_SESION_SEGUNDOS
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi import Cookie
from itsdangerous import BadSignature
from time import monotonic
from functools import lru_cache
from application.exceptions import DemasiadosIntentos
from infrastructure.security.limitador_intentos_en_memoria import LimitadorIntentosEnMemoria
from datetime import date, datetime, time, timedelta, timezone
from domain.exceptions import DatoSolicitudInvalido
from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico
from pathlib import Path
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from random import randint
from domain.entities.solicitud import Solicitud, ZONA_COLOMBIA
from infrastructure.security.limitador_envios_en_memoria import LimitadorEnviosEnMemoria


load_dotenv()

app = FastAPI(title="Lavadoras API")


class SolicitudRespuesta(BaseModel):
    id: int
    id_electrodomestico: int | None
    id_tipo_servicio: int | None
    tipo_electrodomestico: str | None
    tipo_servicio: str | None
    problema: str
    fecha_solicitada: date
    hora_solicitada: time
    fecha: date
    hora_inicial: time
    hora_final: time
    estado: str
    nombre_cliente: str | None
    telefono_cliente: str | None


class ServicioRespuesta(BaseModel):
    id: int
    id_electrodomestico: int | None
    id_tipo_servicio: int | None
    tipo_electrodomestico: str | None
    tipo_servicio: str | None
    problema: str
    fecha_hora_inicio: datetime
    fecha_hora_fin: datetime
    duracion_estimada: int
    fecha_hora_inicio_real: datetime | None
    fecha_hora_fin_real: datetime | None
    duracion_real: int | None
    estado: str


class LoginEntrada(BaseModel):
    nombre_usuario: str
    password: str


class SolicitudEntrada(BaseModel):
    tipo_electrodomestico: TipoElectrodomestico
    tipo_servicio: CategoriaServicio
    problema: str
    fecha: date
    hora_inicial: time
    nombre_cliente: str
    telefono_cliente: str
    referencia_extra: str = ""  # honeypot
    acepta_datos: bool = False


def obtener_repo_servicios():
    return SqlServerServicioRepository(os.getenv("DB_CONNECTION_STRING"))


def obtener_repo_solicitudes():
    return SqlServerSolicitudRepository(os.getenv("DB_CONNECTION_STRING"))


def obtener_repo_usuario():
    return SqlServerUsuarioRepository(os.getenv("DB_CONNECTION_STRING"))


def obtener_reloj():
    return lambda: datetime.now(timezone.utc)


def obtener_hasheador():
    return Argon2Hasheador()


@lru_cache
def obtener_limitador():
    return LimitadorIntentosEnMemoria(limite=5, espera=900, reloj=monotonic)


@lru_cache
def obtener_limitador_solicitudes():
    return LimitadorEnviosEnMemoria(limite=10, espera=3600, reloj=monotonic)


def obtener_serializador():
    return URLSafeTimedSerializer(os.getenv("CLAVE_SECRETA"))


def obtener_cookie_segura():
    return os.getenv("COOKIE_SEGURA", "false").lower() == "true"


def exigir_sesion(
    session: str | None = Cookie(default=None),
    serializador=Depends(obtener_serializador),
):
    if session is None:
        raise HTTPException(status_code=401, detail="Sesion invalida")
    try:
        serializador.loads(session, max_age=DURACION_SESION_SEGUNDOS)
    except BadSignature:
        raise HTTPException(status_code=401, detail="Sesion invalida")


def a_respuesta(s):
    return SolicitudRespuesta(
        id=s.id,
        id_electrodomestico=s.id_electrodomestico,
        id_tipo_servicio=s.id_tipo_servicio,
        tipo_electrodomestico=s.tipo_electrodomestico.value if s.tipo_electrodomestico else None,
        tipo_servicio=s.tipo_servicio.value if s.tipo_servicio else None,
        problema=s.problema,
        fecha_solicitada=s.fecha_solicitada,
        hora_solicitada=s.hora_solicitada,
        fecha=s.fecha,
        hora_inicial=s.hora_inicial,
        hora_final=s.hora_final,
        estado=s.estado.name,
        nombre_cliente=s.nombre_cliente,
        telefono_cliente=s.telefono_cliente,
    )


def a_respuesta_servicio(s):
    return ServicioRespuesta(
        id=s.id,
        id_electrodomestico=s.id_electrodomestico,
        id_tipo_servicio=s.id_tipo_servicio,
        tipo_electrodomestico=s.tipo_electrodomestico.value if s.tipo_electrodomestico else None,
        tipo_servicio=s.tipo_servicio.value if s.tipo_servicio else None,
        problema=s.problema,
        fecha_hora_inicio=s.fecha_hora_inicio,
        fecha_hora_fin=s.fecha_hora_fin,
        duracion_estimada=s.duracion_estimada,
        fecha_hora_inicio_real=s.fecha_hora_inicio_real,
        fecha_hora_fin_real=s.fecha_hora_fin_real,
        duracion_real=s.duracion_real,
        estado=s.estado.name,
    )


def respuesta_senuelo(entrada, ahora):
    """Simula el éxito para un bot sin guardar nada."""
    local = ahora.astimezone(ZONA_COLOMBIA)
    fin = datetime.combine(date.min, entrada.hora_inicial) + timedelta(
        minutes=Solicitud.DURACION_ESTIMADA_MINUTOS
    )
    cuerpo = SolicitudRespuesta(
        **entrada.model_dump(exclude={"referencia_extra", "tipo_electrodomestico", "tipo_servicio", "acepta_datos"}),
        id=randint(100, 9999),
        id_electrodomestico=None,
        id_tipo_servicio=None,
        tipo_electrodomestico=entrada.tipo_electrodomestico.value,
        tipo_servicio=entrada.tipo_servicio.value,
        fecha_solicitada=local.date(),
        hora_solicitada=local.time(),
        hora_final=fin.time(),
        estado="ENVIADA",
    )
    return JSONResponse(status_code=201, content=cuerpo.model_dump(mode="json"))


@app.get("/health")
def estado():
    return {"estado": "ok"}


@app.get("/solicitudes", response_model=list[SolicitudRespuesta], dependencies=[Depends(exigir_sesion)])
def listar_solicitudes(repo=Depends(obtener_repo_solicitudes)):
    solicitudes = ListarSolicitudes(repo).ejecutar()
    return [a_respuesta(s) for s in solicitudes]


@app.post("/solicitudes", response_model=SolicitudRespuesta, status_code=201)
def crear_solicitud(
    entrada: SolicitudEntrada,
    request: Request,
    repo=Depends(obtener_repo_solicitudes),
    reloj=Depends(obtener_reloj),
    limitador=Depends(obtener_limitador_solicitudes),
):
    ip = request.client.host
    if limitador.esta_bloqueada(ip):
        raise HTTPException(
            status_code=429,
            detail="Has enviado muchas solicitudes, intenta más tarde",
            headers={"Retry-After": str(limitador.segundos_restantes(ip))},
        )
    if entrada.referencia_extra:
        limitador.registrar_fallo(ip)
        return respuesta_senuelo(entrada, reloj())

    dto = SolicitudDTO(
        id=None,
        tipo_electrodomestico=entrada.tipo_electrodomestico,
        tipo_servicio=entrada.tipo_servicio,
        problema=entrada.problema,
        fecha=entrada.fecha,
        hora_inicial=entrada.hora_inicial,
        nombre_cliente=entrada.nombre_cliente,
        telefono_cliente=entrada.telefono_cliente,
        acepta_datos=entrada.acepta_datos,
    )
    try:
        solicitud = CrearSolicitud(repo, reloj).ejecutar(dto)
    except DatoSolicitudInvalido as error:
        raise HTTPException(status_code=422, detail={"campo": error.campo, "mensaje": str(error)})
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    limitador.registrar_fallo(ip)
    return a_respuesta(solicitud)


@app.post("/solicitudes/{solicitud_id}/rechazar", response_model=SolicitudRespuesta, dependencies=[Depends(exigir_sesion)])
def rechazar_solicitud(solicitud_id: int, repo=Depends(obtener_repo_solicitudes)):
    try:
        solicitud = RechazarSolicitud(repo).ejecutar(solicitud_id)
    except SolicitudNoEncontrada:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    return a_respuesta(solicitud)


@app.post("/solicitudes/{solicitud_id}/convertir", response_model=ServicioRespuesta, status_code=201, dependencies=[Depends(exigir_sesion)])
def convertir_solicitud(
    solicitud_id: int,
    repo_solicitudes=Depends(obtener_repo_solicitudes),
    repo_servicios=Depends(obtener_repo_servicios),
):
    try:
        servicio = ConvertirSolicitudEnServicio(repo_solicitudes, repo_servicios).ejecutar(solicitud_id)
    except SolicitudNoEncontrada:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    return a_respuesta_servicio(servicio)


def ejecutar_transicion(caso_uso, servicio_id):
    try:
        servicio = caso_uso.ejecutar(servicio_id)
    except ServicioNoEncontrado:
        raise HTTPException(status_code=404, detail="Servicio no encontrado")
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
    return a_respuesta_servicio(servicio)


@app.post("/servicios/{servicio_id}/proximo-a-iniciar", response_model=ServicioRespuesta, dependencies=[Depends(exigir_sesion)])
def marcar_servicio_proximo_a_iniciar(servicio_id: int, repo=Depends(obtener_repo_servicios)):
    return ejecutar_transicion(MarcarServicioProximoAIniciar(repo), servicio_id)


@app.post("/servicios/{servicio_id}/iniciar", response_model=ServicioRespuesta, dependencies=[Depends(exigir_sesion)])
def iniciar_servicio(servicio_id: int, repo=Depends(obtener_repo_servicios)):
    return ejecutar_transicion(IniciarServicio(repo), servicio_id)


@app.post("/servicios/{servicio_id}/finalizar", response_model=ServicioRespuesta, dependencies=[Depends(exigir_sesion)])
def finalizar_servicio(servicio_id: int, repo=Depends(obtener_repo_servicios)):
    return ejecutar_transicion(FinalizarServicio(repo), servicio_id)


@app.get("/servicios/hoy", response_model=list[ServicioRespuesta], dependencies=[Depends(exigir_sesion)])
def mostrar_citas_hoy(repo=Depends(obtener_repo_servicios)):
    servicios = MostrarCitasHoy(repo).ejecutar()
    return [a_respuesta_servicio(s) for s in servicios]


@app.post("/login")
def login(
    entrada: LoginEntrada,
    request: Request,
    response: Response,
    repo=Depends(obtener_repo_usuario),
    hasheador=Depends(obtener_hasheador),
    limitador=Depends(obtener_limitador),
    serializador=Depends(obtener_serializador),
    cookie_segura=Depends(obtener_cookie_segura),
):
    try:
        nombre = IniciarSesion(repo, hasheador, limitador).ejecutar(
            entrada.nombre_usuario, entrada.password, request.client.host
        )
    except CredencialesInvalidas:
        raise HTTPException(status_code=401, detail="Credenciales Invalidas")
    except DemasiadosIntentos as error:
        raise HTTPException(status_code=429, detail=str(error))
    response.set_cookie(
        key="session",
        value=serializador.dumps(nombre),
        httponly=True,
        max_age=DURACION_SESION_SEGUNDOS,
        samesite="strict",
        secure=cookie_segura,
    )
    return {"nombre_usuario": nombre}


@app.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="session")
    return {"mensaje": "Sesión cerrada"}


CARPETA_WEB = Path(__file__).parent / "web"
app.mount("/static", StaticFiles(directory=CARPETA_WEB), name="static")


@app.get("/solicitar", include_in_schema=False)
def pagina_solicitar():
    return FileResponse(CARPETA_WEB / "solicitar.html")


@app.get("/privacidad", include_in_schema=False)
def pagina_privacidad():
    return FileResponse(CARPETA_WEB / "privacidad.html")