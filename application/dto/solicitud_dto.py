from dataclasses import dataclass
from datetime import date, time

from domain.enum.categoriaservicio import CategoriaServicio
from domain.enum.tipoelectrodomestico import TipoElectrodomestico


@dataclass
class SolicitudDTO:
    id: int
    tipo_electrodomestico: TipoElectrodomestico
    tipo_servicio: CategoriaServicio
    problema: str
    fecha: date
    hora_inicial: time
    nombre_cliente: str
    telefono_cliente: str
    acepta_datos: bool = False