from domain.repositories.usuario_repository import UsuarioRepository
from application.interfaces.hasheador_password import HasheadorPassword
from application.exceptions import CredencialesInvalidas
from application.interfaces.limitador_intentos import LimitadorIntentos
from application.exceptions import DemasiadosIntentos

class IniciarSesion:
    def __init__(self, usuario_repository: UsuarioRepository, hasheador: HasheadorPassword, limitador: LimitadorIntentos):
        self.usuario_repository = usuario_repository
        self.hasheador = hasheador
        self.limitador= limitador

    def ejecutar(self, nombre_usuario, password, clave):
        if self.limitador.esta_bloqueada(clave):
            raise DemasiadosIntentos()

        usuario = self.usuario_repository.obtener_por_nombre(nombre_usuario)
        if not usuario or not self.hasheador.verificar(password, usuario.password_hash):
            self.limitador.registrar_fallo(clave)
            raise CredencialesInvalidas()

        self.limitador.reiniciar(clave)
        return nombre_usuario