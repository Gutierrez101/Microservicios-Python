from camunda_orchestration_sdk import ConnectedJobContext, JobFailure, WorkerConfig
from app.application.notificar_asegurado import NotificarAseguradoUseCase


_use_case = NotificarAseguradoUseCase()


async def notificar_asegurado(job: ConnectedJobContext) -> dict[str, object]:
    variables = job.variables.to_dict()
    siniestro_id = variables.get("siniestroId")
    estado_final = variables.get("estadoFinal")
    if not siniestro_id or not estado_final:
        raise JobFailure(
            message="Se requieren las variables 'siniestroId' y 'estadoFinal'.",
            retries=2,
            retry_back_off=3000,
        )
    resultado = _use_case.ejecutar(
        siniestro_id=str(siniestro_id),
        estado_final=str(estado_final),
        destinatario=variables.get("correoAsegurado"),
    )
    job.log.info(resultado["mensajeNotificacion"])
    print(f"[MS-Notificaciones] {resultado['mensajeNotificacion']} Destino: {resultado['destinatarioNotificacion']}")
    return resultado


def registrar_workers(client) -> None:
    client.create_job_worker(
        config=WorkerConfig(
            job_type="notificar-asegurado",
            job_timeout_milliseconds=30000,
            max_concurrent_jobs=5,
            worker_name="ms-notificaciones-python",
        ),
        callback=notificar_asegurado,
    )
    print("[MS-Notificaciones] Worker registrado: notificar-asegurado")
