import asyncio
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI

from routes.cartridge import router as cartridge_router
from routes.launch import router as launch_router

from services.cartridge_manager import CartridgeManager
from services.emulator_manager import EmulatorManager
from services.process_manager import ProcessManager
from services.usb_mount import ensure_usb_mounted


BASE_DIR = Path(__file__).parent
CARTRIDGE_PATH = Path("/mnt/emustation-usb")
EMULATOR_CONFIG = BASE_DIR / "config" / "emulators.json"

load_dotenv(BASE_DIR.parent / "frontend" / ".env")

cartridge_manager = CartridgeManager(
    CARTRIDGE_PATH,
    # Linux uses the one shared mount point. Windows scans removable drive letters.
    scan_usb=os.name == "nt",
)
emulator_manager = EmulatorManager(EMULATOR_CONFIG)
process_manager = ProcessManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Also runs when Uvicorn is started directly, not only through Start_EmuStation.sh.
    await asyncio.to_thread(ensure_usb_mounted)
    await asyncio.to_thread(app.state.cartridge_manager.detect_cartridge)

    monitor_task = asyncio.create_task(app.state.cartridge_manager.monitor())
    try:
        yield
    finally:
        monitor_task.cancel()
        try:
            await monitor_task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="Game Console API",
    description="Cartridge detection and game launching API",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.cartridge_manager = cartridge_manager
app.state.emulator_manager = emulator_manager
app.state.process_manager = process_manager

app.include_router(cartridge_router)
app.include_router(launch_router)


@app.get("/")
def home():
    return {"message": "Game Console API is running"}
