from app.infrastructure.pasarela_simulada import PasarelaPagoSimulada


class EjecutarPagoUseCase:
    def __init__(self, pasarela: PasarelaPagoSimulada):
        self.pasarela = pasarela

    def ejecutar(self, siniestro_id: str, monto: float, simular_fallo: bool = False) -> dict:
        if monto <= 0:
            raise ValueError("El monto autorizado debe ser mayor que cero.")

        respuesta = self.pasarela.ejecutar_pago(
            siniestro_id=siniestro_id,
            monto=monto,
            simular_fallo=simular_fallo,
        )
        if respuesta.exitoso:
            return {
                "pagoExitoso": True,
                "referenciaPago": respuesta.referencia,
                "estadoFinal": "PAGADO",
                "motivoRechazo": "",
            }
        return {
            "pagoExitoso": False,
            "referenciaPago": "",
            "motivoRechazo": respuesta.motivo,
        }
