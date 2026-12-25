from dataclasses import dataclass
from datetime import date, time


@dataclass
class SolicitudDTO:
    id: int
    id_electrodomestico: int
    id_tipo_servicio: int
    problema: str
    fecha: date
    hora_inicial: time
    nombre_cliente: str
    telefono_cliente: str