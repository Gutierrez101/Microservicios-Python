from typing import Protocol
from app.domain.entities.poliza import Poliza


class PolizaRepository(Protocol):
    def obtener_por_numero(self, numero: str) -> Poliza | None:
        ...
