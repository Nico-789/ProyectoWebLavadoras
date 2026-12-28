from application.interfaces.hasheador_password import HasheadorPassword
from application.interfaces.hasheador_password import HasheadorPassword
from application.interfaces.limitador_intentos import LimitadorIntentos

class HasheadorFalso(HasheadorPassword):
    def hashear(self, password):
        return f"hash-falso:{password}"

    def verificar(self, password, password_hash):
        return password_hash == self.hashear(password)
    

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
        if self.reloj() - self.bloqueado_desde[clave] >= self.espera:
            self.reiniciar(clave)
            return False
        return True

    def registrar_fallo(self, clave):
        self.fallos[clave] = self.fallos.get(clave, 0) + 1
        if self.fallos[clave] == self.limite:
            self.bloqueado_desde[clave] = self.reloj()

    def reiniciar(self, clave):
        self.fallos.pop(clave, None)
        self.bloqueado_desde.pop(clave, None)


class RelojFalso:
    def __init__(self):
        self.segundos = 0

    def __call__(self):
        return self.segundos

    def avanzar(self, segundos):
        self.segundos += segundos