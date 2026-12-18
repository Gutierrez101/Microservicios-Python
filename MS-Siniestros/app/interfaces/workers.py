from camunda_orchestration_sdk import ConnectedJobContext, JobFailure, WorkerConfig

from app.application.use_cases import (
    CalcularIndemnizacionUseCase,
    RegistrarRechazoUseCase,
    ReservarFondosUseCase,
    ValidarCoberturaUseCase,
)
from app.infrastructure.repositories import InMemoryFondosRepository, InMemoryPolizaRepository


_polizas = InMemoryPolizaRepository()
_fondos = InMemoryFondosRepository(saldo_inicial=20000.0)
_validar = ValidarCoberturaUseCase(_polizas)
_calcular = CalcularIndemnizacionUseCase()
_reservar = ReservarFondosUseCase(_fondos)
_rechazar = RegistrarRechazoUseCase()


def _requerir(variables: dict, nombre: str):
    valor = variables.get(nombre)
    if valor is None or valor == "":
        raise JobFailure(message=f"Falta la variable obligatoria '{nombre}'.", retries=2, retry_back_off=3000)
    return valor


async def validar_cobertura(job: ConnectedJobContext) -> dict[str, object]:

    variables = job.variables.to_dict()

    # Mostrar todos los datos recibidos desde Camunda
    job.log.info(
        f"[DEBUG VALIDAR COBERTURA] "
        f"Job: {job.job_key} | "
        f"Variables: {variables}"
    )

    # Validar variables obligatorias
    poliza_id = str(_requerir(variables, "polizaId"))
    tipo = str(_requerir(variables, "tipoSiniestro"))

    # Ejecutar caso de uso
    resultado = _validar.ejecutar(poliza_id, tipo)

    job.log.info(
        f"[VALIDACION COMPLETADA] "
        f"Cobertura válida: {resultado['coberturaValida']}"
    )

    return resultado


async def calcular_indemnizacion(job: ConnectedJobContext) -> dict[str, object]:
    variables = job.variables.to_dict()
    monto_solicitado = float(_requerir(variables, "montoSolicitado"))
    limite = float(_requerir(variables, "limiteCobertura"))
    resultado = _calcular.ejecutar(monto_solicitado, limite)
    job.log.info(f"Indemnización calculada: {resultado['montoCalculado']}")
    return resultado


async def reservar_fondos(job: ConnectedJobContext) -> dict[str, object]:
    variables = job.variables.to_dict()
    siniestro_id = str(_requerir(variables, "siniestroId"))
    monto_autorizado = float(_requerir(variables, "montoAutorizado"))
    monto_calculado = float(_requerir(variables, "montoCalculado"))
    resultado = _reservar.ejecutar(siniestro_id, monto_autorizado, monto_calculado)
    job.log.info(f"Reserva de fondos para {siniestro_id}: {resultado['fondosReservados']}")
    return resultado


async def registrar_rechazo(job: ConnectedJobContext) -> dict[str, object]:
    variables = job.variables.to_dict()
    resultado = _rechazar.ejecutar(
        motivo=variables.get("motivoRechazo"),
        siniestro_id=variables.get("siniestroId"),
    )
    job.log.warning(f"Siniestro {resultado['siniestroId']} rechazado: {resultado['motivoRechazo']}")
    return resultado


def registrar_workers(client) -> None:
    definiciones = [
        ("validar-cobertura", validar_cobertura),
        ("calcular-indemnizacion", calcular_indemnizacion),
        ("reservar-fondos", reservar_fondos),
        ("registrar-rechazo", registrar_rechazo),
    ]
    for job_type, callback in definiciones:
        client.create_job_worker(
            config=WorkerConfig(
                job_type=job_type,
                job_timeout_milliseconds=30000,
                max_concurrent_jobs=5,
                worker_name="ms-siniestros-python",
            ),
            callback=callback,
        )
        print(f"[MS-Siniestros] Worker registrado: {job_type}")
