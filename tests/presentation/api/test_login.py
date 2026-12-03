import pytest
from infrastructure.repositories.in_memory_usuario_repository import InMemoryUsuarioRepository
from domain.entities.usuario import Usuario
from tests.application.fakes import HasheadorFalso
from fastapi.testclient import TestClient
from itsdangerous import URLSafeTimedSerializer
from infrastructure.repositories.in_memory_solicitud_repository import InMemorySolicitudRepository
from presentation.api.main import (
    app,
    obtener_repo_usuario,
    obtener_hasheador,
    obtener_serializador,
    obtener_cookie_segura,
    obtener_repo_solicitudes
)


@pytest.fixture
def repo():
    return InMemoryUsuarioRepository()


@pytest.fixture
def usuario_papa(repo):
    repo.guardar(Usuario(None, "papa", HasheadorFalso().hashear("clave123")))

@pytest.fixture
def repo_solicitudes():
    return InMemorySolicitudRepository()



@pytest.fixture
def cliente(repo,repo_solicitudes):
    app.dependency_overrides[obtener_repo_usuario] = lambda: repo
    app.dependency_overrides[obtener_hasheador] = lambda: HasheadorFalso()
    app.dependency_overrides[obtener_serializador] = lambda: URLSafeTimedSerializer("clave-de-prueba")
    app.dependency_overrides[obtener_cookie_segura] = lambda: True
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_login_con_credenciales_validas_responde_200(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert respuesta.status_code == 200


def test_login_con_credenciales_validas_fija_la_cookie_de_sesion(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert "session" in respuesta.cookies


def test_login_con_password_incorrecta_responde_401(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "otra123"})

    assert respuesta.status_code == 401


def test_login_con_password_incorrecta_no_fija_la_cookie_de_sesion(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "otra123"})

    assert "session" not in respuesta.cookies


def test_login_con_credenciales_validas_firma_la_cookie_de_sesion(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert respuesta.cookies["session"] != "papa"


def test_login_con_credenciales_validas_fija_la_cookie_como_httponly(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert "httponly" in respuesta.headers["set-cookie"].lower()


def test_login_con_credenciales_validas_fija_la_cookie_con_vencimiento(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert "max-age=3600" in respuesta.headers["set-cookie"].lower()


def test_login_con_credenciales_validas_fija_la_cookie_con_samesite_strict(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert "samesite=strict" in respuesta.headers["set-cookie"].lower()


def test_login_con_credenciales_validas_fija_la_cookie_como_secure(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert "secure" in respuesta.headers["set-cookie"].lower()


def test_login_con_password_incorrecta_responde_detalle_generico(cliente, usuario_papa):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "otra123"})

    assert respuesta.json()["detail"] == "Credenciales Invalidas"


def test_login_con_usuario_inexistente_responde_401(cliente):
    respuesta = cliente.post("/login", json={"nombre_usuario": "nicolas", "password": "clave123"})

    assert respuesta.status_code == 401


def test_logout_responde_200(cliente):
    respuesta = cliente.post("/logout")

    assert respuesta.status_code == 200


def test_logout_borra_la_cookie_de_sesion(cliente):
    respuesta = cliente.post("/logout")

    assert "max-age=0" in respuesta.headers["set-cookie"].lower()

