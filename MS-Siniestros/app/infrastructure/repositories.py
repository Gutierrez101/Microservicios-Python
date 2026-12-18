from threading import Lock
from app.domain.entities.poliza import Poliza


class InMemoryPolizaRepository:
    """Repositorio de demostración. Sustituir por persistencia real en producción."""

    def __init__(self):
        self._polizas = {
            "POL-001": Poliza("POL-001", True, ("ACCIDENTE",), 15000.0),
            "POL-002": Poliza("POL-002", False, ("ACCIDENTE",), 10000.0),
            "POL-003": Poliza("POL-003", True, ("ROBO",), 8000.0),
        }

    def obtener_por_numero(self, numero: str) -> Poliza | None:
        return self._polizas.get(numero)


class InMemoryFondosRepository:
    """Reserva fondos en memoria con protección básica frente a duplicados."""

    def __init__(self, saldo_inicial: float = 20000.0):
        self._saldo = float(saldo_inicial)
        self._reservas: dict[str, float] = {}
        self._lock = Lock()

    def reservar(self, siniestro_id: str, monto: float) -> bool:
        with self._lock:
            if siniestro_id in self._reservas:
                # Si Camunda reentrega el mismo job, no se descuenta dos veces.
                return self._reservas[siniestro_id] == monto
            if monto <= 0 or monto > self._saldo:
                return False
            self._saldo = round(self._saldo - monto, 2)
            self._reservas[siniestro_id] = monto
            return True

    @property
    def saldo_disponible(self) -> float:
        with self._lock:
            return self._saldo
