from typing import Protocol


class FondosRepository(Protocol):
    def reservar(self, siniestro_id: str, monto: float) -> bool:
        ...
