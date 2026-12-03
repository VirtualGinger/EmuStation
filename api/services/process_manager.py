import os
import signal
import subprocess
import threading
import time

IS_WINDOWS = os.name == "nt"


class ProcessManager:
    """Owns the emulator process and all processes in its launch process group."""

    def __init__(self):
        self.process = None
        self.lock = threading.Lock()

    def start(self, command):
        if not isinstance(command, list) or not command:
            raise ValueError("Invalid launch command")
        if not all(isinstance(arg, str) and arg for arg in command):
            raise ValueError("Launch command must contain non-empty strings")

        with self.lock:
            if self.process is not None:
                leader_running = self.process.poll() is None
                descendants_running = not IS_WINDOWS and self._group_exists(self.process.pid)
                if leader_running or descendants_running:
                    raise RuntimeError("An emulator is already running")

            creationflags = subprocess.CREATE_NEW_PROCESS_GROUP if IS_WINDOWS else 0
            self.process = subprocess.Popen(
                command,
                start_new_session=not IS_WINDOWS,
                creationflags=creationflags,
            )
            return {"running": True, "pid": self.process.pid}

    def get_status(self):
        with self.lock:
            if self.process is None:
                return {"running": False, "pid": None, "return_code": None}

            return_code = self.process.poll()
            group_running = self._group_exists(self.process.pid) if not IS_WINDOWS and return_code is not None else return_code is None
            return {
                "running": bool(return_code is None or group_running),
                "pid": self.process.pid if return_code is None else None,
                "return_code": return_code,
            }

    def pause(self):
        return {"paused": self._signal_group(signal.SIGSTOP if not IS_WINDOWS else None)}

    def resume(self):
        self._signal_group(signal.SIGCONT if not IS_WINDOWS else None)
        return {"paused": False}

    @staticmethod
    def _group_exists(pid):
        try:
            os.killpg(pid, 0)
            return True
        except ProcessLookupError:
            return False
        except PermissionError:
            return True

    def _signal_group(self, sig):
        with self.lock:
            if self.process is None or self.process.poll() is not None:
                return False
            if IS_WINDOWS:
                return False
            try:
                os.killpg(self.process.pid, sig)
                return True
            except ProcessLookupError:
                return False

    def stop(self):
        with self.lock:
            process = self.process
            if process is None:
                return {"running": False, "message": "No emulator is running"}

            pid = process.pid
            if IS_WINDOWS:
                if process.poll() is None:
                    subprocess.run(
                        ["taskkill", "/PID", str(pid), "/T", "/F"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        check=False,
                    )
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            else:
                # Signal the complete session/process group, including RPCS3 children.
                try:
                    os.killpg(pid, signal.SIGTERM)
                    # A stopped game must be continued before it can act on SIGTERM.
                    os.killpg(pid, signal.SIGCONT)
                except ProcessLookupError:
                    pass

                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    process.poll()
                    if not self._group_exists(pid):
                        break
                    time.sleep(0.05)

                # Kill any remaining child process even if the RPCS3 leader exited.
                if self._group_exists(pid):
                    try:
                        os.killpg(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    kill_deadline = time.monotonic() + 1.0
                    while time.monotonic() < kill_deadline and self._group_exists(pid):
                        time.sleep(0.05)

                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()

            still_running = self._group_exists(pid) if not IS_WINDOWS else process.poll() is None
            return {
                "running": bool(still_running),
                "message": "Emulator shutdown complete" if not still_running else "Emulator is still shutting down",
            }
