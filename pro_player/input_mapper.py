"""Global keyboard and mouse to Android ADB input mapping."""
from __future__ import annotations
import json
import threading
from .config import CONFIG_DIR
from . import sdk

PROFILE_FILE = CONFIG_DIR / "game_controls.json"
CALIBRATION_FILE = CONFIG_DIR / "mouse_calibration.json"
PROFILE_LIBRARY_FILE = CONFIG_DIR / "game_profiles.json"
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


def _clean_profile_name(name: str) -> str:
    name=str(name).strip()
    if not name or len(name)>32 or any(ch in name for ch in '\\\\/:*?"<>|'):
        raise ValueError("Invalid profile name. Use 1-32 characters and avoid filename-reserved symbols.")
    return name

def _default_library() -> dict:
    return {"Default": {key:value.copy() for key,value in DEFAULT_PROFILE.items()}}

def list_game_profiles() -> list[str]:
    try:
        data=json.loads(PROFILE_LIBRARY_FILE.read_text(encoding="utf-8"))
        if isinstance(data,dict):
            names=[_clean_profile_name(k) for k,v in data.items() if isinstance(v,dict)]
            return sorted(set(names),key=str.casefold)
    except (OSError,ValueError,TypeError):
        pass
    return ["Default"]

def load_game_profile(name: str) -> dict:
    name=_clean_profile_name(name)
    try:
        data=json.loads(PROFILE_LIBRARY_FILE.read_text(encoding="utf-8"))
        stored=data.get(name) if isinstance(data,dict) else None
        if isinstance(stored,dict):
            result={key:value.copy() for key,value in DEFAULT_PROFILE.items()}
            for trigger,spec in stored.items():
                if trigger in result and isinstance(spec,dict):
                    result[trigger]=parse_action(str(spec.get("type",""))+":"+str(spec.get("value","")))
            return result
    except (OSError,ValueError,TypeError):
        pass
    if name=="Default":
        return load_profile()
    raise ValueError("Game profile not found: "+name)

def save_game_profile(name: str, profile: dict) -> list[str]:
    name=_clean_profile_name(name)
    clean={}
    for trigger in DEFAULT_PROFILE:
        if trigger not in profile:
            raise ValueError("Missing mapping: "+trigger)
        spec=profile[trigger]
        clean[trigger]=parse_action(str(spec.get("type",""))+":"+str(spec.get("value","")))
    data={}
    try:
        loaded=json.loads(PROFILE_LIBRARY_FILE.read_text(encoding="utf-8"))
        if isinstance(loaded,dict):data=loaded
    except (OSError,ValueError,TypeError):
        pass
    data[name]=clean
    CONFIG_DIR.mkdir(parents=True,exist_ok=True)
    PROFILE_LIBRARY_FILE.write_text(json.dumps(data,indent=2),encoding="utf-8")
    return sorted(data,key=str.casefold)


def export_game_profile(name: str, destination) -> dict:
    name=_clean_profile_name(name)
    payload={"format":"pro-player-game-controls","version":1,"name":name,"mappings":load_game_profile(name)}
    from pathlib import Path
    path=Path(destination)
    path.write_text(json.dumps(payload,indent=2),encoding="utf-8")
    return payload

def import_game_profile(source, name: str | None = None) -> tuple[str,list[str]]:
    from pathlib import Path
    try:
        payload=json.loads(Path(source).read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError) as exc:
        raise ValueError("Could not read a valid profile file: "+str(exc))
    if not isinstance(payload,dict) or payload.get("format")!="pro-player-game-controls" or payload.get("version")!=1:
        raise ValueError("Unsupported PRO PLAYER profile file.")
    chosen=_clean_profile_name(name or payload.get("name","Imported"))
    mappings=payload.get("mappings")
    if not isinstance(mappings,dict):
        raise ValueError("Profile file has no valid mappings.")
    names=save_game_profile(chosen,mappings)
    return chosen,names

def delete_game_profile(name: str) -> list[str]:
    name=_clean_profile_name(name)
    if name=="Default":
        raise ValueError("The Default profile cannot be deleted.")
    try:
        data=json.loads(PROFILE_LIBRARY_FILE.read_text(encoding="utf-8"))
    except (OSError,ValueError,TypeError):
        raise ValueError("No saved game profiles were found.")
    if not isinstance(data,dict) or name not in data:
        raise ValueError("Game profile not found: "+name)
    del data[name]
    PROFILE_LIBRARY_FILE.write_text(json.dumps(data,indent=2),encoding="utf-8")
    return sorted(data,key=str.casefold)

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



def load_mouse_calibration() -> dict | None:
    """Load the desktop rectangle occupied by the emulator display."""
    try:
        data=json.loads(CALIBRATION_FILE.read_text(encoding="utf-8"))
        left,top,width,height=(int(data[k]) for k in ("left","top","width","height"))
        if width<20 or height<20 or width>20000 or height>20000:
            return None
        return {"left":left,"top":top,"width":width,"height":height}
    except (OSError,ValueError,TypeError,KeyError):
        return None

def save_mouse_calibration(left,top,width,height) -> dict:
    values={"left":int(left),"top":int(top),"width":int(width),"height":int(height)}
    if values["width"]<20 or values["height"]<20 or values["width"]>20000 or values["height"]>20000:
        raise ValueError("Emulator window width and height must be 20-20000 pixels.")
    if abs(values["left"])>50000 or abs(values["top"])>50000:
        raise ValueError("Desktop left/top values are outside the supported range.")
    CONFIG_DIR.mkdir(parents=True,exist_ok=True)
    CALIBRATION_FILE.write_text(json.dumps(values,indent=2),encoding="utf-8")
    return values

def map_pointer_to_android(mouse_x:int,mouse_y:int,calibration:dict,screen_width:int,screen_height:int):
    """Scale a desktop pointer coordinate into Android display pixels."""
    left,top=int(calibration["left"]),int(calibration["top"])
    width,height=int(calibration["width"]),int(calibration["height"])
    if width<=0 or height<=0 or screen_width<=0 or screen_height<=0:
        raise ValueError("Calibration and Android display dimensions must be positive.")
    if not (left<=mouse_x<left+width and top<=mouse_y<top+height):
        return None
    x=round((mouse_x-left)*screen_width/width)
    y=round((mouse_y-top)*screen_height/height)
    return min(screen_width-1,max(0,x)),min(screen_height-1,max(0,y))

def dispatch_pointer_tap(serial:str,mouse_x:int,mouse_y:int,calibration:dict):
    """Map a desktop click into the selected emulator's Android display."""
    if not serial.startswith("emulator-") or serial not in sdk.connected_devices():
        return False,"Select a connected Android Emulator instance."
    ok,size=sdk.display_size(serial)
    if not ok:return False,size
    point=map_pointer_to_android(mouse_x,mouse_y,calibration,*size)
    if point is None:return False,"Click was outside the calibrated emulator display."
    adb=sdk.find_tool("adb")
    if not adb:return False,"ADB not found."
    x,y=point
    return sdk.run_command([adb,"-s",serial,"shell","input","tap",str(x),str(y)],10)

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

def start_listener(serial: str, profile: dict, repeat_interval: float = REPEAT_INTERVAL_SECONDS, calibration: dict | None = None):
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
            if calibration is not None:
                threading.Thread(target=dispatch_pointer_tap,args=(serial,int(x),int(y),calibration),daemon=True).start()
            else:
                send_once(trigger)

    key_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    mouse_listener = mouse.Listener(on_click=on_click)
    key_listener.start()
    mouse_listener.start()
    return True, InputListener(key_listener, mouse_listener, stop_event, workers)
