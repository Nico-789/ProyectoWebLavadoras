
from application.use_cases.crear_usuario import CrearUsuario
from infrastructure.security.argon2hasheador import Argon2Hasheador
from infrastructure.repositories.sql_server_usuario_repository import SqlServerUsuarioRepository
import os
import sys


def main():
    
    connection_string = os.environ.get("DB_CONNECTION_STRING")
    password = os.environ.get("USUARIO_PAPA_PASSWORD")

    if not connection_string:
        print("Falta la variable DB_CONNECTION_STRING")
        sys.exit(1)

    if not password:
        print("Falta la variable USUARIO_PAPA_PASSWORD")
        sys.exit(1)


    crear_usuario = CrearUsuario(SqlServerUsuarioRepository(connection_string),Argon2Hasheador())


    try:
        crear_usuario.ejecutar("ManuelMendoza",password)
        print("Usuario creado con exito")
    except ValueError as e:
        print("Error:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()