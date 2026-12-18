from dataclasses import dataclass


@dataclass(frozen=True)
class Poliza:
    numero: str
    activa: bool
    tipos_cubiertos: tuple[str, ...]
    limite_cobertura: float

    def cubre(self, tipo_siniestro: str) -> bool:
        return self.activa and tipo_siniestro.upper() in self.tipos_cubiertos
