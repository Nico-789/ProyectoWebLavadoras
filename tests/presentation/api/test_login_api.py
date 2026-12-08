import pytest
from fastapi.testclient import TestClient
from itsdangerous import URLSafeTimedSerializer

from presentation.api.main import (
    app,
    obtener_repo_usuario,
    obtener_hasheador,
    obtener_limitador,
    obtener_serializador,
)
from application.use_cases.crear_usuario import CrearUsuario
from infrastructure.repositories.in_memory_usuario_repository import InMemoryUsuarioRepository
from infrastructure.security.limitador_intentos_en_memoria import LimitadorIntentosEnMemoria
from tests.application.fakes import HasheadorFalso, RelojFalso


@pytest.fixture
def cliente():
    repo = InMemoryUsuarioRepository()
    hasheador = HasheadorFalso()
    CrearUsuario(repo, hasheador).ejecutar("papa", "clave123")
    limitador = LimitadorIntentosEnMemoria(limite=3, espera=900, reloj=RelojFalso())

    app.dependency_overrides[obtener_repo_usuario] = lambda: repo
    app.dependency_overrides[obtener_hasheador] = lambda: hasheador
    app.dependency_overrides[obtener_limitador] = lambda: limitador
    app.dependency_overrides[obtener_serializador] = lambda: URLSafeTimedSerializer("clave-de-prueba")

    yield TestClient(app)
    app.dependency_overrides.clear()


def test_login_con_credenciales_correctas_devuelve_200(cliente):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert respuesta.status_code == 200


def test_login_con_credenciales_incorrectas_devuelve_401(cliente):
    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "mala"})

    assert respuesta.status_code == 401


def test_login_tras_n_fallos_seguidos_devuelve_429(cliente):
    for _ in range(3):
        cliente.post("/login", json={"nombre_usuario": "papa", "password": "mala"})

    respuesta = cliente.post("/login", json={"nombre_usuario": "papa", "password": "clave123"})

    assert respuesta.status_code == 429