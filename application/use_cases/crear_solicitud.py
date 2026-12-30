from domain.entities.solicitud import Solicitud
from domain.repositories.solicitud_repository import SolicitudRepository
from application.dto.solicitud_dto import SolicitudDTO


class CrearSolicitud:
    def __init__(self, solicitud_repository: SolicitudRepository, ahora):
        self.solicitud_repository = solicitud_repository
        self.ahora = ahora

    def ejecutar(self, dto: SolicitudDTO) -> Solicitud:
        solicitud = Solicitud.nueva(
            ahora=self.ahora(),
            id=dto.id,
            id_electrodomestico=None,
            id_tipo_servicio=None,
            tipo_electrodomestico=dto.tipo_electrodomestico,
            tipo_servicio=dto.tipo_servicio,
            problema=dto.problema,
            fecha=dto.fecha,
            hora_inicial=dto.hora_inicial,
            nombre_cliente=dto.nombre_cliente,
            telefono_cliente=dto.telefono_cliente,
            acepta_datos=dto.acepta_datos
        )
        self.solicitud_repository.guardar(solicitud)
        return solicitud