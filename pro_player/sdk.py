"""Android SDK and ADB discovery helpers."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


def _candidates() -> list[Path]:
    values: list[str] = []
    for key in ("ANDROID_SDK_ROOT", "ANDROID_HOME"):
        if os.environ.get(key):
            values.append(os.environ[key])
    home = Path.home()
    values.extend([
        str(home / "AppData/Local/Android/Sdk"),
        str(home / "Android/Sdk"),
        str(home / "Library/Android/sdk"),
    ])
    return [Path(value).expanduser() for value in values]


def find_sdk() -> Path | None:
    for path in _candidates():
        if path.is_dir() and (path / "platform-tools").is_dir():
            return path
    adb = shutil.which("adb")
    if adb:
        return Path(adb).resolve().parent.parent
    return None


def find_tool(name: str) -> str | None:
    sdk = find_sdk()
    executable = name + (".exe" if os.name == "nt" else "")
    if sdk:
        locations = [
            sdk / "emulator" / executable,
            sdk / "platform-tools" / executable,
        ]
        for path in locations:
            if path.is_file():
                return str(path)
    return shutil.which(name)


def run_command(args: list[str], timeout: int = 15) -> tuple[bool, str]:
    try:
        completed = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout, check=False
        )
        output = (completed.stdout or "") + (completed.stderr or "")
        return completed.returncode == 0, output.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)


def list_avds() -> list[str]:
    emulator = find_tool("emulator")
    if not emulator:
        return []
    ok, output = run_command([emulator, "-list-avds"])
    return [line.strip() for line in output.splitlines() if line.strip()] if ok else []


def adb_devices() -> str:
    adb = find_tool("adb")
    if not adb:
        return "ADB not found. Install Android SDK Platform-Tools."
    ok, output = run_command([adb, "devices"], timeout=20)
    return output if ok else output or "Unable to run ADB."


def launch_avd(name: str) -> tuple[bool, str]:
    emulator = find_tool("emulator")
    if not emulator:
        return False, "Android Emulator was not found. Install it from Android SDK Manager."
    try:
        options = {}
        if os.name == "nt":
            options["creationflags"] = (
                getattr(subprocess, "DETACHED_PROCESS", 0)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            )
        else:
            options["start_new_session"] = True
        subprocess.Popen([emulator, "-avd", name], **options)
        return True, f"Emulator process started for AVD: {name}"
    except OSError as exc:
        return False, str(exc)


def install_apk(apk_path: str) -> tuple[bool, str]:
    adb = find_tool("adb")
    if not adb:
        return False, "ADB not found. Install Android SDK Platform-Tools."
    path = Path(apk_path)
    if not path.is_file() or path.suffix.lower() != ".apk":
        return False, "Choose a valid .apk file."
    return run_command([adb, "install", "-r", str(path)], timeout=180)


def restart_adb() -> tuple[bool, str]:
    adb = find_tool("adb")
    if not adb:
        return False, "ADB not found."
    first_ok, first_output = run_command([adb, "kill-server"])
    second_ok, second_output = run_command([adb, "start-server"], timeout=30)
    return second_ok, "\n".join(x for x in (first_output, second_output) if x)
