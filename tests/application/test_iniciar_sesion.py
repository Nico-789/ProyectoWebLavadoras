import pytest
from application.interfaces.hasheador_password import HasheadorPassword
from domain.entities.usuario import Usuario
from infrastructure.repositories.in_memory_usuario_repository import InMemoryUsuarioRepository
from application.use_cases.iniciar_sesion import IniciarSesion
from application.exceptions import CredencialesInvalidas
from tests.application.fakes import HasheadorFalso
from tests.application.fakes import LimitadorFalso
from application.exceptions import DemasiadosIntentos
from tests.application.fakes import RelojFalso

def crear_usuario(id=None, nombre_usuario="papa", password_hash="hash-de-prueba"):
    return Usuario(id=id, nombre_usuario=nombre_usuario, password_hash=password_hash)

@pytest.fixture
def repo():
    return InMemoryUsuarioRepository()

@pytest.fixture
def reloj():
    return RelojFalso()

@pytest.fixture
def limitador(reloj):
    return LimitadorFalso(limite=3, espera=900, reloj=reloj)

@pytest.fixture
def hasheador():
    return HasheadorFalso()

@pytest.fixture
def iniciar_sesion(repo, hasheador, limitador):
    repo.guardar(crear_usuario(password_hash=hasheador.hashear("clave123")))
    return IniciarSesion(repo, hasheador, limitador)

def test_iniciar_sesion_con_credenciales_correctas_devuelve_el_nombre_de_usuario(repo,limitador):
    hasheador = HasheadorFalso()
    repo.guardar(crear_usuario(password_hash=hasheador.hashear("clave123")))
    caso_uso = IniciarSesion(repo, hasheador,limitador)

    resultado = caso_uso.ejecutar("papa", "clave123","127.0.0.1")

    assert resultado == "papa"

def test_iniciar_sesion_con_contrasena_incorrecta_lanza_credenciales_invalidas(repo,limitador):
    hasheador=HasheadorFalso()
    repo.guardar(crear_usuario(password_hash=hasheador.hashear("clave123")))
    caso_uso = IniciarSesion(repo, hasheador,limitador)

    with pytest.raises(CredencialesInvalidas, match="^USUARIO O CONTRASEÑA INCORRECTOS$"):
        caso_uso.ejecutar("papa", "contraseña145","127.0.0.1")


def test_iniciar_sesion_con_usuario_inexistente_lanza_credenciales_invalidas(repo,limitador):
    hasheador=HasheadorFalso()
    caso_uso = IniciarSesion(repo, hasheador,limitador)
    with pytest.raises(CredencialesInvalidas, match="^USUARIO O CONTRASEÑA INCORRECTOS$"):
        caso_uso.ejecutar("papa", "contraseña145","127.0.0.1")

def test_iniciar_sesion_tras_n_fallos_seguidos_lanza_demasiados_intentos(iniciar_sesion,limitador):
    for _ in range(3):
        with pytest.raises(CredencialesInvalidas):
            iniciar_sesion.ejecutar("papa", "mala", "127.0.0.1")

    with pytest.raises(DemasiadosIntentos, match="DEMASIADOS INTENTOS"):
        iniciar_sesion.ejecutar("papa", "clave123", "127.0.0.1")

def test_iniciar_sesion_con_login_correcto_reinicia_el_contador_de_fallos(iniciar_sesion):
    for _ in range(2):
        with pytest.raises(CredencialesInvalidas):
            iniciar_sesion.ejecutar("papa", "mala", "127.0.0.1")

    iniciar_sesion.ejecutar("papa", "clave123", "127.0.0.1")

    for _ in range(2):
        with pytest.raises(CredencialesInvalidas):
            iniciar_sesion.ejecutar("papa", "mala", "127.0.0.1")

    assert iniciar_sesion.ejecutar("papa", "clave123", "127.0.0.1") == "papa"

def test_iniciar_sesion_con_fallos_de_una_ip_no_bloquea_a_otra_ip(iniciar_sesion):
    for _ in range(3):
        with pytest.raises(CredencialesInvalidas):
            iniciar_sesion.ejecutar("papa", "mala", "10.0.0.1")

        with pytest.raises(DemasiadosIntentos):
            iniciar_sesion.ejecutar("papa", "clave123", "10.0.0.1")
    assert iniciar_sesion.ejecutar("papa", "clave123", "10.0.0.2") == "papa"

def test_iniciar_sesion_pasado_el_tiempo_de_espera_permite_volver_a_intentar(iniciar_sesion, reloj):
    for _ in range(3):
        with pytest.raises(CredencialesInvalidas):
            iniciar_sesion.ejecutar("papa", "mala", "127.0.0.1")

    reloj.avanzar(900)

    assert iniciar_sesion.ejecutar("papa", "clave123", "127.0.0.1") == "papa"

def test_iniciar_sesion_con_fallos_de_una_ip_no_bloquea_a_otra_ip(iniciar_sesion):
    for _ in range(3):
        with pytest.raises(CredencialesInvalidas):
            iniciar_sesion.ejecutar("papa", "mala", "10.0.0.1")

    with pytest.raises(DemasiadosIntentos):
        iniciar_sesion.ejecutar("papa", "clave123", "10.0.0.1")

    assert iniciar_sesion.ejecutar("papa", "clave123", "10.0.0.2") == "papa"