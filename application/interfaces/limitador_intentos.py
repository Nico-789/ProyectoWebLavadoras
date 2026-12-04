from abc import ABC, abstractmethod


class LimitadorIntentos(ABC):
    @abstractmethod
    def esta_bloqueada(self, clave: str) -> bool:
        """¿Esta clave está bloqueada ahora mismo?"""

    @abstractmethod
    def registrar_fallo(self, clave: str) -> None:
        """Suma un fallo."""

    @abstractmethod
    def reiniciar(self, clave: str) -> None:
        """Pone los fallos en cero."""