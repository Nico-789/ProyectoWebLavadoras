from application.interfaces.limitador_intentos import LimitadorIntentos


class LimitadorIntentosEnMemoria(LimitadorIntentos):
    def __init__(self, limite, espera, reloj):
        self.limite = limite
        self.espera = espera
        self.reloj = reloj
        self._fallos = {}
        self._bloqueado_desde = {}

    def esta_bloqueada(self, clave):
        if self._fallos.get(clave, 0) < self.limite:
            return False
        if self.reloj() - self._bloqueado_desde[clave] >= self.espera:
            self.reiniciar(clave)
            return False
        return True

    def registrar_fallo(self, clave):
        self._fallos[clave] = self._fallos.get(clave, 0) + 1
        if self._fallos[clave] == self.limite:
            self._bloqueado_desde[clave] = self.reloj()

    def reiniciar(self, clave):
        self._fallos.pop(clave, None)
        self._bloqueado_desde.pop(clave, None)