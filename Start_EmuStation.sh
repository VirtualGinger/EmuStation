#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
API_DIR="$PROJECT_DIR/api"

printf 'EmuStation Start\n'
printf '[1/4] Checking and mounting USB cartridge\n'
if ! "$PROJECT_DIR/scripts/ensure_usb_mounted.sh"; then
    echo "WARNING: No valid cartridge mounted; API will start without a cartridge."
fi

printf '[2/4] Activating Python environment\n'
cd "$API_DIR"
if [[ -d .venv ]]; then
    source .venv/bin/activate
elif [[ -d venv ]]; then
    source venv/bin/activate
else
    echo "ERROR: Python virtual environment not found in $API_DIR" >&2
    exit 1
fi

printf '[3/4] Checking API port\n'
if ss -ltn 2>/dev/null | grep -qE '127\.0\.0\.1:8000|0\.0\.0\.0:8000|\[::\]:8000'; then
    echo "ERROR: Port 8000 is already in use. Stop the existing API first." >&2
    exit 1
fi

printf '[4/4] Starting API at http://127.0.0.1:8000\n'
printf 'Press Ctrl+C to stop.\n'
exec uvicorn main:app --host 127.0.0.1 --port 8000
