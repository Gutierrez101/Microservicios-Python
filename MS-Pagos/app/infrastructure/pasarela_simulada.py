from threading import Lock
from uuid import uuid4
from app.domain.pago import ResultadoPago


class PasarelaPagoSimulada:
    """Simula un proveedor externo. No procesa dinero real."""

    def __init__(self):
        self._pagos_por_siniestro: dict[str, ResultadoPago] = {}
        self._lock = Lock()

    def ejecutar_pago(self, siniestro_id: str, monto: float, simular_fallo: bool = False) -> ResultadoPago:
        with self._lock:
            # Evita crear dos pagos en caso de reentrega del mismo job en este proceso.
            if siniestro_id in self._pagos_por_siniestro:
                return self._pagos_por_siniestro[siniestro_id]

            if simular_fallo:
                resultado = ResultadoPago(
                    exitoso=False,
                    referencia="",
                    motivo="La pasarela simulada rechazó la operación.",
                )
            else:
                resultado = ResultadoPago(
                    exitoso=True,
                    referencia=f"PAY-{uuid4().hex[:10].upper()}",
                )

            self._pagos_por_siniestro[siniestro_id] = resultado
            return resultado
