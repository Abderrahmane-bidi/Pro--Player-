"""Global keyboard and mouse to Android ADB input mapping."""
from __future__ import annotations
import json
import threading
from .config import CONFIG_DIR
from . import sdk

PROFILE_FILE = CONFIG_DIR / "game_controls.json"
REPEAT_INTERVAL_SECONDS = 0.12
DEFAULT_PROFILE = {
    "w": {"type": "keyevent", "value": "19"},
    "a": {"type": "keyevent", "value": "21"},
    "s": {"type": "keyevent", "value": "20"},
    "d": {"type": "keyevent", "value": "22"},
    "space": {"type": "keyevent", "value": "62"},
    "mouse_left": {"type": "tap", "value": "640,360"},
    "mouse_right": {"type": "tap", "value": "640,360"},
}

def parse_action(spec: str) -> dict:
    """Parse keyevent:KEYCODE or tap:X,Y mapping syntax."""
    if not isinstance(spec, str) or ":" not in spec:
        raise ValueError("Use keyevent:NUMBER or tap:X,Y.")
    kind, value = spec.strip().lower().split(":", 1)
    if kind == "keyevent":
        if not value.isdigit() or not 0 <= int(value) <= 300:
            raise ValueError("Android keycode must be a number from 0 to 300.")
        return {"type": "keyevent", "value": str(int(value))}
    if kind == "tap":
        parts = value.split(",")
        if len(parts) != 2 or not all(part.strip().isdigit() for part in parts):
            raise ValueError("Tap coordinates must look like 640,360.")
        x, y = (int(part.strip()) for part in parts)
        if not 0 <= x <= 10000 or not 0 <= y <= 10000:
            raise ValueError("Tap coordinates must be between 0 and 10000.")
        return {"type": "tap", "value": f"{x},{y}"}
    raise ValueError("Action type must be keyevent or tap.")

def load_profile() -> dict:
    profile = {key: value.copy() for key, value in DEFAULT_PROFILE.items()}
    try:
        stored = json.loads(PROFILE_FILE.read_text(encoding="utf-8"))
        if isinstance(stored, dict):
            for trigger, spec in stored.items():
                if trigger in profile and isinstance(spec, dict):
                    profile[trigger] = parse_action(
                        str(spec.get("type", "")) + ":" + str(spec.get("value", ""))
                    )
    except (OSError, ValueError, TypeError):
        pass
    return profile

def save_profile(profile: dict) -> None:
    clean = {}
    for trigger in DEFAULT_PROFILE:
        if trigger not in profile:
            raise ValueError("Missing mapping: " + trigger)
        spec = profile[trigger]
        clean[trigger] = parse_action(
            str(spec.get("type", "")) + ":" + str(spec.get("value", ""))
        )
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    PROFILE_FILE.write_text(json.dumps(clean, indent=2), encoding="utf-8")

def dispatch_action(serial: str, trigger: str, profile: dict | None = None):
    """Send one configured action to a connected Android emulator."""
    if not serial.startswith("emulator-") or serial not in sdk.connected_devices():
        return False, "Select a connected Android Emulator instance."
    profile = profile or load_profile()
    spec = profile.get(trigger)
    if not spec:
        return False, "No action is configured for " + trigger
    adb = sdk.find_tool("adb")
    if not adb:
        return False, "ADB not found."
    if spec["type"] == "keyevent":
        return sdk.run_command([adb, "-s", serial, "shell", "input", "keyevent", spec["value"]], 10)
    x, y = spec["value"].split(",")
    return sdk.run_command([adb, "-s", serial, "shell", "input", "tap", x, y], 10)

def repeat_while_held(held: threading.Event, stop_event: threading.Event, dispatch,
                      interval: float = REPEAT_INTERVAL_SECONDS):
    """Repeat discrete Android key events while the physical key remains held."""
    while held.is_set() and not stop_event.is_set():
        dispatch()
        if stop_event.wait(interval):
            break

class InputListener:
    def __init__(self, keyboard_listener, mouse_listener, stop_event, workers):
        self.keyboard_listener = keyboard_listener
        self.mouse_listener = mouse_listener
        self.stop_event = stop_event
        self.workers = workers

    def stop(self):
        self.stop_event.set()
        self.keyboard_listener.stop()
        self.mouse_listener.stop()
        for worker in self.workers:
            worker.join(timeout=0.2)

def start_listener(serial: str, profile: dict, repeat_interval: float = REPEAT_INTERVAL_SECONDS):
    """Listen globally without suppressing host input; route actions to one emulator."""
    if not serial.startswith("emulator-") or serial not in sdk.connected_devices():
        return False, "Select a connected Android Emulator instance."
    try:
        from pynput import keyboard, mouse
    except ImportError:
        return False, "Install requirements.txt first (pynput is required)."

    pressed = {}
    lock = threading.Lock()
    stop_event = threading.Event()
    workers = []

    def send_once(trigger):
        threading.Thread(target=dispatch_action, args=(serial, trigger, profile), daemon=True).start()

    def on_press(key):
        trigger = getattr(key, "char", None)
        trigger = trigger.lower() if trigger else getattr(key, "name", None)
        spec = profile.get(trigger)
        if not spec:
            return
        with lock:
            if trigger in pressed or stop_event.is_set():
                return
            held = threading.Event()
            held.set()
            pressed[trigger] = held
        if spec["type"] == "keyevent":
            def dispatch():
                if not stop_event.is_set() and held.is_set():
                    dispatch_action(serial, trigger, profile)
            worker = threading.Thread(
                target=repeat_while_held, args=(held, stop_event, dispatch, repeat_interval), daemon=True
            )
            workers.append(worker)
            worker.start()
        else:
            send_once(trigger)

    def on_release(key):
        trigger = getattr(key, "char", None)
        trigger = trigger.lower() if trigger else getattr(key, "name", None)
        with lock:
            held = pressed.pop(trigger, None)
        if held is not None:
            held.clear()

    def on_click(x, y, button, pressed_now):
        if not pressed_now:
            return
        trigger = "mouse_left" if button == mouse.Button.left else "mouse_right" if button == mouse.Button.right else None
        if trigger in profile:
            send_once(trigger)

    key_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    mouse_listener = mouse.Listener(on_click=on_click)
    key_listener.start()
    mouse_listener.start()
    return True, InputListener(key_listener, mouse_listener, stop_event, workers)
