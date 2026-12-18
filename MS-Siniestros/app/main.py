import asyncio
import os

from camunda_orchestration_sdk import CamundaAsyncClient
from app.interfaces.workers import registrar_workers


async def main() -> None:
    # El SDK carga el .env de la carpeta actual al crear el cliente.
    os.environ.setdefault("CAMUNDA_LOAD_ENVFILE", "true")
    print("[MS-Siniestros] Conectando con Camunda usando la configuración .env")
    async with CamundaAsyncClient() as client:
        registrar_workers(client)
        print("[MS-Siniestros] Workers activos. Esperando trabajos...")
        await client.run_workers()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[MS-Siniestros] Servicio detenido.")
