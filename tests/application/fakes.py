from application.interfaces.hasheador_password import HasheadorPassword
from application.interfaces.limitador_intentos import LimitadorIntentos


class HasheadorFalso(HasheadorPassword):
    def hashear(self, password):
        return f"hash-falso:{password}"

    def verificar(self, password, password_hash):
        return password_hash == self.hashear(password)

class LimitadorFalso(LimitadorIntentos):
    def __init__(self, limite):
        self.limite = limite
        self.fallos = {}

    def esta_bloqueada(self, clave):
        return self.fallos.get(clave,0) >= self.limite

    def registrar_fallo(self, clave):
        self.fallos[clave] = self.fallos.get(clave,0) + 1

    def reiniciar(self, clave):
        self.fallos.pop(clave, 0)