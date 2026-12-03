"""Shared USB cartridge mount helper used by API startup."""

import os
import subprocess
from pathlib import Path


API_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = API_DIR.parent
MOUNT_SCRIPT = PROJECT_DIR / "scripts" / "ensure_usb_mounted.sh"


def ensure_usb_mounted(timeout: int = 90) -> bool:
    """Attempt to mount a prepared USB cartridge at /mnt/emustation-usb.

    The script uses sudo for the mount operation. When called from a terminal,
    sudo may prompt for the user's password. API startup is allowed to continue
    without a cartridge so the frontend can still display its no-cartridge UI.
    """
    if os.name == "nt":
        return True

    if not MOUNT_SCRIPT.is_file():
        print(f"[USB] Mount helper not found: {MOUNT_SCRIPT}")
        return False

    try:
        result = subprocess.run(
            ["bash", str(MOUNT_SCRIPT)],
            cwd=PROJECT_DIR,
            check=False,
            timeout=timeout,
            text=True,
            capture_output=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"[USB] Could not run USB mount helper: {error}")
        return False

    if result.returncode != 0:
        print("[USB] No cartridge was mounted. API will continue without one.")
        return False

    return True
