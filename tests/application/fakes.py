from application.interfaces.hasheador_password import HasheadorPassword
from application.interfaces.limitador_intentos import LimitadorIntentos


class HasheadorFalso(HasheadorPassword):
    def hashear(self, password):
        return f"hash-falso:{password}"

    def verificar(self, password, password_hash):
        return password_hash == self.hashear(password)

class RelojFalso:
    def __init__(self):
        self.ahora = 0

    def avanzar(self, segundos):
        self.ahora += segundos


class LimitadorFalso(LimitadorIntentos):
    def __init__(self, limite, espera, reloj):
        self.limite = limite
        self.espera = espera
        self.reloj = reloj
        self.fallos = {}
        self.bloqueado_desde = {}

    def esta_bloqueada(self, clave):
        if self.fallos.get(clave, 0) < self.limite:
            return False
        if self.reloj.ahora - self.bloqueado_desde[clave] >= self.espera:
            self.reiniciar(clave)
            return False
        return True

    def registrar_fallo(self, clave):
        self.fallos[clave] = self.fallos.get(clave, 0) + 1
        if self.fallos[clave] == self.limite:
            self.bloqueado_desde[clave] = self.reloj.ahora

    def reiniciar(self, clave):
        self.fallos.pop(clave, None)
        self.bloqueado_desde.pop(clave, None)