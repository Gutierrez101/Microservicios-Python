from dataclasses import dataclass


@dataclass(frozen=True)
class ResultadoPago:
    exitoso: bool
    referencia: str
    motivo: str = ""
