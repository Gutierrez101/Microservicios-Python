from app.domain.ports.poliza_repository import PolizaRepository
from app.domain.ports.fondos_repository import FondosRepository


class ValidarCoberturaUseCase:
    def __init__(self, polizas: PolizaRepository):
        self.polizas = polizas

    def ejecutar(self, poliza_id: str, tipo_siniestro: str) -> dict:
        poliza = self.polizas.obtener_por_numero(poliza_id)
        if poliza is None:
            return {
                "coberturaValida": False,
                "motivoRechazo": f"No existe la póliza {poliza_id}.",
                "limiteCobertura": 0.0,
            }
        if not poliza.activa:
            return {
                "coberturaValida": False,
                "motivoRechazo": f"La póliza {poliza_id} no está activa.",
                "limiteCobertura": poliza.limite_cobertura,
            }
        if not poliza.cubre(tipo_siniestro):
            return {
                "coberturaValida": False,
                "motivoRechazo": f"La póliza {poliza_id} no cubre el tipo {tipo_siniestro}.",
                "limiteCobertura": poliza.limite_cobertura,
            }
        return {
            "coberturaValida": True,
            "motivoRechazo": "",
            "limiteCobertura": poliza.limite_cobertura,
        }


class CalcularIndemnizacionUseCase:
    def ejecutar(self, monto_solicitado: float, limite_cobertura: float) -> dict:
        if monto_solicitado <= 0:
            raise ValueError("El monto solicitado debe ser mayor que cero.")
        if limite_cobertura <= 0:
            raise ValueError("El límite de cobertura debe ser mayor que cero.")
        monto = round(min(monto_solicitado, limite_cobertura), 2)
        return {"montoCalculado": monto}


class ReservarFondosUseCase:
    def __init__(self, fondos: FondosRepository):
        self.fondos = fondos

    def ejecutar(self, siniestro_id: str, monto_autorizado: float, monto_calculado: float) -> dict:
        if monto_autorizado <= 0:
            return {
                "fondosReservados": False,
                "motivoRechazo": "El monto autorizado debe ser mayor que cero.",
            }
        if monto_autorizado > monto_calculado:
            return {
                "fondosReservados": False,
                "motivoRechazo": "El monto autorizado supera el monto calculado.",
            }
        reservado = self.fondos.reservar(siniestro_id, round(monto_autorizado, 2))
        return {
            "fondosReservados": reservado,
            "montoReservado": round(monto_autorizado, 2) if reservado else 0.0,
            "motivoRechazo": "" if reservado else "No existen fondos suficientes para reservar.",
        }


class RegistrarRechazoUseCase:
    def ejecutar(self, motivo: str | None, siniestro_id: str | None) -> dict:
        return {
            "estadoFinal": "RECHAZADO",
            "motivoRechazo": motivo or "Solicitud rechazada durante el proceso de autorización.",
            "rechazoRegistrado": True,
            "siniestroId": siniestro_id or "SIN-ID-NO-INFORMADO",
        }
