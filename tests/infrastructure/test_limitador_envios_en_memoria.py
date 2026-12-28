import pytest

from infrastructure.security.limitador_envios_en_memoria import LimitadorEnviosEnMemoria
from tests.application.fakes import RelojFalso


@pytest.fixture
def reloj():
    return RelojFalso()


@pytest.fixture
def limitador(reloj):
    return LimitadorEnviosEnMemoria(limite=3, espera=3600, reloj=reloj)


def registrar(limitador, veces, clave="1.1.1.1"):
    for _ in range(veces):
        limitador.registrar_fallo(clave)


def test_limitar_envios_bajo_el_limite_no_bloquea(limitador):
    registrar(limitador, 2)
    assert not limitador.esta_bloqueada("1.1.1.1")


def test_limitar_envios_al_llegar_al_limite_bloquea(limitador):
    registrar(limitador, 3)
    assert limitador.esta_bloqueada("1.1.1.1")


def test_limitar_envios_con_otra_ip_no_bloquea(limitador):
    registrar(limitador, 3)
    assert not limitador.esta_bloqueada("2.2.2.2")


def test_limitar_envios_al_vencer_la_ventana_desbloquea(limitador, reloj):
    registrar(limitador, 3)
    reloj.avanzar(3600)
    assert not limitador.esta_bloqueada("1.1.1.1")


def test_limitar_envios_de_ventanas_distintas_no_los_acumula(limitador, reloj):
    registrar(limitador, 2)
    reloj.avanzar(3600)
    registrar(limitador, 1)
    assert not limitador.esta_bloqueada("1.1.1.1")


def test_limitar_envios_bloqueado_informa_segundos_restantes(limitador, reloj):
    registrar(limitador, 3)
    reloj.avanzar(600.5)
    assert limitador.segundos_restantes("1.1.1.1") == 3000