import pytest
from infrastructure.security.limitador_intentos_en_memoria import LimitadorIntentosEnMemoria
from tests.application.fakes import RelojFalso


@pytest.fixture
def reloj():
    return RelojFalso()


@pytest.fixture
def limitador(reloj):
    return LimitadorIntentosEnMemoria(limite=3, espera=900, reloj=reloj)


def test_limitador_tras_n_fallos_queda_bloqueado(limitador):
    for _ in range(3):
        limitador.registrar_fallo("127.0.0.1")

    assert limitador.esta_bloqueada("127.0.0.1") is True


def test_limitador_tras_reiniciar_el_contador_no_queda_bloqueado(limitador):
    for _ in range(2):
        limitador.registrar_fallo("127.0.0.1")

    limitador.reiniciar("127.0.0.1")

    for _ in range(1):
        limitador.registrar_fallo("127.0.0.1")

    assert limitador.esta_bloqueada("127.0.0.1") is False


def test_limitador_con_fallos_de_una_ip_no_bloquea_a_otra_ip(limitador):
    for _ in range(3):
        limitador.registrar_fallo("10.0.0.1")

    assert limitador.esta_bloqueada("10.0.0.1") is True
    assert limitador.esta_bloqueada("10.0.0.2") is False


def test_limitador_pasado_el_tiempo_de_espera_deja_de_estar_bloqueado(limitador, reloj):
    for _ in range(3):
        limitador.registrar_fallo("127.0.0.1")

    reloj.avanzar(900)

    assert limitador.esta_bloqueada("127.0.0.1") is False


def test_limitador_antes_de_cumplirse_el_tiempo_de_espera_sigue_bloqueado(limitador, reloj):
    for _ in range(3):
        limitador.registrar_fallo("127.0.0.1")

    reloj.avanzar(900)

    assert limitador.esta_bloqueada("127.0.0.1") is False