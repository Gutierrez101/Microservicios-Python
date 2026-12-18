from camunda_orchestration_sdk import ConnectedJobContext, JobFailure, WorkerConfig
from app.application.ejecutar_pago import EjecutarPagoUseCase
from app.infrastructure.pasarela_simulada import PasarelaPagoSimulada


_use_case = EjecutarPagoUseCase(PasarelaPagoSimulada())


async def ejecutar_pago(job: ConnectedJobContext) -> dict[str, object]:
    variables = job.variables.to_dict()
    siniestro_id = variables.get("siniestroId")
    monto = variables.get("montoAutorizado")

    if not siniestro_id:
        raise JobFailure(message="Falta la variable 'siniestroId'.", retries=2, retry_back_off=3000)
    if monto is None:
        raise JobFailure(message="Falta la variable 'montoAutorizado'.", retries=2, retry_back_off=3000)

    resultado = _use_case.ejecutar(
        siniestro_id=str(siniestro_id),
        monto=float(monto),
        simular_fallo=bool(variables.get("simularPagoFallido", False)),
    )
    job.log.info(f"Resultado del pago para {siniestro_id}: {resultado['pagoExitoso']}")
    return resultado


def registrar_workers(client) -> None:
    client.create_job_worker(
        config=WorkerConfig(
            job_type="ejecutar-pago",
            job_timeout_milliseconds=30000,
            max_concurrent_jobs=5,
            worker_name="ms-pagos-python",
        ),
        callback=ejecutar_pago,
    )
    print("[MS-Pagos] Worker registrado: ejecutar-pago")
