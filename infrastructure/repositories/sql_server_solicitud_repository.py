import pyodbc
from domain.repositories.solicitud_repository import SolicitudRepository
from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico
from domain.entities.solicitud import Solicitud
from domain.enum.estadosolicitud import EstadoSolicitud


class SqlServerSolicitudRepository(SolicitudRepository):
    def __init__(self, connection_string: str):
        self._connection_string = connection_string

    def obtener_por_id(self, id: int) -> Solicitud | None:
        with pyodbc.connect(self._connection_string) as conexion:
            fila = conexion.execute(
                "SELECT id, id_electrodomestico, id_tipo_servicio, problema, "
                "fecha_solicitada, hora_solicitada, fecha, hora_inicial, hora_final, estado, "
                "nombre_cliente, telefono_cliente, tipo_electrodomestico, tipo_servicio, "
                "fecha_autorizacion_datos, version_aviso "
                "FROM Solicitud WHERE id = ?",
                (id,),
            ).fetchone()

        if fila is None:
            return None

        return self._fila_a_solicitud(fila)

    def guardar(self, solicitud: Solicitud) -> None:
        valores = (
            solicitud.id_electrodomestico,
            solicitud.id_tipo_servicio,
            solicitud.problema,
            solicitud.fecha_solicitada,
            solicitud.hora_solicitada,
            solicitud.fecha,
            solicitud.hora_inicial,
            solicitud.hora_final,
            solicitud.estado.name,
            solicitud.nombre_cliente,
            solicitud.telefono_cliente,
            solicitud.tipo_electrodomestico.value if solicitud.tipo_electrodomestico else None,
            solicitud.tipo_servicio.value if solicitud.tipo_servicio else None,
            solicitud.fecha_autorizacion_datos,
            solicitud.version_aviso,
        )
        conexion = pyodbc.connect(self._connection_string)
        try:
            if solicitud.id is None:
                cursor = conexion.execute(
                    "INSERT INTO Solicitud (id_electrodomestico, id_tipo_servicio, problema, "
                    "fecha_solicitada, hora_solicitada, fecha, hora_inicial, hora_final, estado, "
                    "nombre_cliente, telefono_cliente, tipo_electrodomestico, tipo_servicio, "
                    "fecha_autorizacion_datos, version_aviso) "
                    "OUTPUT INSERTED.id "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    valores,
                )
                solicitud.id = cursor.fetchone()[0]
            else:
                conexion.execute(
                    "UPDATE Solicitud SET id_electrodomestico=?, id_tipo_servicio=?, problema=?, "
                    "fecha_solicitada=?, hora_solicitada=?, fecha=?, hora_inicial=?, hora_final=?, "
                    "estado=?, nombre_cliente=?, telefono_cliente=?, "
                    "tipo_electrodomestico=?, tipo_servicio=?, "
                    "fecha_autorizacion_datos=?, version_aviso=? WHERE id = ?",
                    (*valores, solicitud.id),
                )
            conexion.commit()
        finally:
            conexion.close()

    def listar_por_estado(self, estado):
        with pyodbc.connect(self._connection_string) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT id, id_electrodomestico, id_tipo_servicio, problema, "
                "fecha_solicitada, hora_solicitada, fecha, hora_inicial, hora_final, estado, "
                "nombre_cliente, telefono_cliente, tipo_electrodomestico, tipo_servicio, "
                "fecha_autorizacion_datos, version_aviso "
                "FROM Solicitud WHERE estado = ?",
                (estado.name,),
            )
            filas = cursor.fetchall()
            return [self._fila_a_solicitud(fila) for fila in filas]

    def listar_todas(self):
        with pyodbc.connect(self._connection_string) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                "SELECT id, id_electrodomestico, id_tipo_servicio, problema, "
                "fecha_solicitada, hora_solicitada, fecha, hora_inicial, hora_final, estado, "
                "nombre_cliente, telefono_cliente, tipo_electrodomestico, tipo_servicio, "
                "fecha_autorizacion_datos, version_aviso "
                "FROM Solicitud ORDER BY hora_solicitada"
            )
            filas = cursor.fetchall()
            return [self._fila_a_solicitud(fila) for fila in filas]

    def eliminar(self, id):
        conexion = pyodbc.connect(self._connection_string)
        try:
            cursor = conexion.cursor()
            cursor.execute(
                "DELETE FROM Solicitud WHERE id = ?",
                (id,),
            )
            conexion.commit()
            return cursor.rowcount > 0
        finally:
            conexion.close()

    def _fila_a_solicitud(self, fila):
        return Solicitud(
            id=fila.id,
            id_electrodomestico=fila.id_electrodomestico,
            id_tipo_servicio=fila.id_tipo_servicio,
            problema=fila.problema,
            fecha_solicitada=fila.fecha_solicitada,
            hora_solicitada=fila.hora_solicitada,
            fecha=fila.fecha,
            hora_inicial=fila.hora_inicial,
            estado=EstadoSolicitud[fila.estado],
            nombre_cliente=fila.nombre_cliente,
            telefono_cliente=fila.telefono_cliente,
            tipo_electrodomestico=(
                TipoElectrodomestico(fila.tipo_electrodomestico)
                if fila.tipo_electrodomestico else None
            ),
            tipo_servicio=(
                CategoriaServicio(fila.tipo_servicio) if fila.tipo_servicio else None
            ),
            fecha_autorizacion_datos=fila.fecha_autorizacion_datos,
            version_aviso=fila.version_aviso,
        )