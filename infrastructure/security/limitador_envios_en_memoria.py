from math import ceil

from infrastructure.security.limitador_intentos_en_memoria import LimitadorIntentosEnMemoria


class LimitadorEnviosEnMemoria(LimitadorIntentosEnMemoria):
    """Ventana fija: empieza con el primer envío y dura `espera` segundos."""

    def __init__(self, limite, espera, reloj):
        super().__init__(limite, espera, reloj)
        self._inicio_ventana = {}

    def esta_bloqueada(self, clave):
        self._descartar_si_vencio(clave)
        return self._fallos.get(clave, 0) >= self.limite

    def registrar_fallo(self, clave):
        self._descartar_si_vencio(clave)
        self._inicio_ventana.setdefault(clave, self.reloj())
        super().registrar_fallo(clave)

    def segundos_restantes(self, clave):
        if not self.esta_bloqueada(clave):
            return 0
        return ceil(self._inicio_ventana[clave] + self.espera - self.reloj())

    def reiniciar(self, clave):
        super().reiniciar(clave)
        self._inicio_ventana.pop(clave, None)

    def _descartar_si_vencio(self, clave):
        inicio = self._inicio_ventana.get(clave)
        if inicio is not None and self.reloj() - inicio >= self.espera:
            self.reiniciar(clave)