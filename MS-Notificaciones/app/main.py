import asyncio
import os

from camunda_orchestration_sdk import CamundaAsyncClient
from app.interfaces.workers import registrar_workers


async def main() -> None:
    os.environ.setdefault("CAMUNDA_LOAD_ENVFILE", "true")
    async with CamundaAsyncClient() as client:
        registrar_workers(client)
        print("[MS-Notificaciones] Worker activo. Esperando trabajos...")
        await client.run_workers()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[MS-Notificaciones] Servicio detenido.")
