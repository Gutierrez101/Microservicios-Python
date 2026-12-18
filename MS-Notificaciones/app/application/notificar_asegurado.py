class NotificarAseguradoUseCase:
    def ejecutar(self, siniestro_id: str, estado_final: str, destinatario: str | None = None) -> dict:
        if estado_final not in {"PAGADO", "RECHAZADO"}:
            raise ValueError("El estado final debe ser PAGADO o RECHAZADO.")

        # En este prototipo solo se registra la notificación en consola.
        # Aquí se conectaría un proveedor de correo/SMS real.
        destino = destinatario or "asegurado-demo@ejemplo.com"
        return {
            "notificacionEnviada": True,
            "destinatarioNotificacion": destino,
            "mensajeNotificacion": f"El siniestro {siniestro_id} finalizó con estado {estado_final}.",
        }
