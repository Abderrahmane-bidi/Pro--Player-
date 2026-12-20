"""Android SDK and ADB discovery and emulator control."""
from __future__ import annotations
import os, shutil, subprocess
from pathlib import Path

def _candidates():
    values=[os.environ[k] for k in ("ANDROID_SDK_ROOT","ANDROID_HOME") if os.environ.get(k)]
    h=Path.home()
    values += [str(h/"AppData/Local/Android/Sdk"),str(h/"Android/Sdk"),str(h/"Library/Android/sdk")]
    return [Path(v).expanduser() for v in values]

def find_sdk():
    for p in _candidates():
        if p.is_dir() and (p/"platform-tools").is_dir(): return p
    adb=shutil.which("adb")
    return Path(adb).resolve().parent.parent if adb else None

def find_tool(name):
    root=find_sdk(); exe=name+(".exe" if os.name=="nt" else "")
    if root:
        for p in (root/"emulator"/exe,root/"platform-tools"/exe):
            if p.is_file(): return str(p)
        if name == "avdmanager":
            for p in sorted((root/"cmdline-tools").glob("*/bin/"+exe), reverse=True):
                if p.is_file(): return str(p)
            legacy=root/"tools"/"bin"/exe
            if legacy.is_file(): return str(legacy)
    return shutil.which(name)

def run_command(args,timeout=15):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=timeout,check=False)
        return p.returncode==0,((p.stdout or "")+(p.stderr or "")).strip()
    except (OSError,subprocess.TimeoutExpired) as e: return False,str(e)

def list_avds():
    tool=find_tool("emulator")
    if not tool:return []
    ok,out=run_command([tool,"-list-avds"])
    return [x.strip() for x in out.splitlines() if x.strip()] if ok else []

def adb_devices():
    adb=find_tool("adb")
    if not adb:return "ADB not found. Install Android SDK Platform-Tools."
    ok,out=run_command([adb,"devices"],20)
    return out if ok else out or "Unable to run ADB."

def connected_devices():
    adb=find_tool("adb")
    if not adb:return []
    ok,out=run_command([adb,"devices"],20)
    if not ok:return []
    devices=[]
    for line in out.splitlines()[1:]:
        parts=line.split()
        if len(parts)>=2 and parts[1]=="device":
            devices.append(parts[0])
    return devices

def launch_avd(name,ram_mb=2048,cpu_cores=2,resolution="1280x720",gpu="auto"):
    emulator=find_tool("emulator")
    if not emulator:return False,"Android Emulator was not found. Install it from SDK Manager."
    if name not in list_avds():return False,f"Unknown AVD: {name}"
    if not 512<=int(ram_mb)<=8192 or not 1<=int(cpu_cores)<=8:return False,"RAM must be 512-8192 MB and CPU cores 1-8."
    if resolution not in {"960x540","1280x720","1600x900","1920x1080"}:return False,"Unsupported resolution."
    if gpu not in {"auto","host","swiftshader"}:return False,"Unsupported GPU mode."
    args=[emulator,"-avd",name,"-memory",str(int(ram_mb)),"-cores",str(int(cpu_cores)),"-skin",resolution,"-gpu",gpu]
    try:
        opts={}
        if os.name=="nt":opts["creationflags"]=getattr(subprocess,"DETACHED_PROCESS",0)|getattr(subprocess,"CREATE_NEW_PROCESS_GROUP",0)
        else:opts["start_new_session"]=True
        subprocess.Popen(args,**opts)
        return True,f"Started {name} | RAM {ram_mb} MB | CPU {cpu_cores} | {resolution} | GPU {gpu}"
    except OSError as e:return False,str(e)

def install_apk(apk_path, serial=None):
    adb=find_tool("adb"); p=Path(apk_path)
    if not adb:return False,"ADB not found."
    if not p.is_file() or p.suffix.lower()!=".apk":return False,"Choose a valid .apk file."
    devices=connected_devices()
    if serial:
        if serial not in devices:return False,"Selected device is not connected. Refresh ADB devices."
    elif len(devices)==1:
        serial=devices[0]
    elif len(devices)>1:
        return False,"More than one device is connected. Select a target device first."
    else:
        return False,"No connected Android device. Start an emulator first."
    return run_command([adb,"-s",serial,"install","-r",str(p)],180)

def install_apk_to_all_emulators(apk_path):
    """Install one APK on every currently connected Android Emulator, never phones."""
    adb=find_tool("adb");p=Path(apk_path)
    if not adb:return False,"ADB not found."
    if not p.is_file() or p.suffix.lower()!=".apk":return False,"Choose a valid .apk file."
    targets=[serial for serial in connected_devices() if serial.startswith("emulator-")]
    if not targets:return False,"No connected Android Emulator instances were found."
    results=[]
    successes=0
    for serial in targets:
        ok,message=run_command([adb,"-s",serial,"install","-r",str(p)],180)
        if ok:successes+=1
        results.append(f"{serial}: {'OK' if ok else 'FAILED'}"+(f" — {message.strip()}" if message else ""))
    summary=f"Installed on {successes}/{len(targets)} emulator(s).\\n"+"\\n".join(results)
    return successes==len(targets),summary

def _valid_package_name(package):
    import re
    return bool(re.fullmatch(r"[A-Za-z0-9_]+(?:\\.[A-Za-z0-9_]+)+", str(package or "")))

def _emulator_target(serial):
    if not serial or not str(serial).startswith("emulator-"):
        return False,"App management is restricted to Android Emulator instances; physical phones are not supported."
    if serial not in connected_devices():
        return False,"Selected emulator is not connected."
    return True,""

def list_installed_apps(serial):
    """List third-party packages installed on a connected Android Emulator."""
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    valid,message=_emulator_target(serial)
    if not valid:return False,message
    ok,out=run_command([adb,"-s",serial,"shell","pm","list","packages","-3"],30)
    if not ok:return False,out or "Unable to list installed apps."
    packages=sorted({line.strip().removeprefix("package:") for line in out.splitlines()
                     if line.strip().startswith("package:")})
    return True,packages

def launch_installed_app(serial,package):
    """Launch an installed third-party app on one emulator."""
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    valid,message=_emulator_target(serial)
    if not valid:return False,message
    if not _valid_package_name(package):return False,"Invalid Android package name."
    return run_command([adb,"-s",serial,"shell","monkey","-p",package,"-c","android.intent.category.LAUNCHER","1"],30)

def uninstall_installed_app(serial,package):
    """Uninstall one package from an emulator, never a physical phone."""
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    valid,message=_emulator_target(serial)
    if not valid:return False,message
    if not _valid_package_name(package):return False,"Invalid Android package name."
    return run_command([adb,"-s",serial,"uninstall",package],60)

def restart_adb():
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    run_command([adb,"kill-server"])
    return run_command([adb,"start-server"],30)

def device_status(serial):
    """Return basic Android device information for a connected ADB target."""
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    if serial not in connected_devices():return False,"Selected device is not connected."
    fields=[
        ("Model","ro.product.model"),
        ("Android","ro.build.version.release"),
        ("API level","ro.build.version.sdk"),
        ("ABI","ro.product.cpu.abi"),
    ]
    lines=[]
    for label,prop in fields:
        ok,value=run_command([adb,"-s",serial,"shell","getprop",prop],15)
        lines.append(f"{label}: {value if ok and value else 'Unknown'}")
    ok,mem=run_command([adb,"-s",serial,"shell","cat","/proc/meminfo"],15)
    if ok:
        for line in mem.splitlines():
            if line.startswith(("MemTotal:","MemAvailable:")):
                lines.append(line.strip())
    return True,"\n".join(lines)

def stop_device(serial):
    """Request a clean shutdown of one connected emulator instance."""
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    if serial not in connected_devices():return False,"Selected device is not connected."
    if not serial.startswith("emulator-"):
        return False,"Stop is available only for Android Emulator instances, not physical phones."
    return run_command([adb,"-s",serial,"emu","kill"],20)

def device_overview():
    """Return a lightweight state summary for every ADB-connected target."""
    adb=find_tool("adb")
    if not adb:
        return False,"ADB not found."
    ok,out=run_command([adb,"devices","-l"],20)
    if not ok:
        return False,out or "Unable to query ADB devices."
    rows=[]
    for line in out.splitlines()[1:]:
        parts=line.split()
        if len(parts)<2 or parts[1] not in {"device","offline","unauthorized"}:
            continue
        serial,state=parts[0],parts[1]
        detail=" ".join(parts[2:])
        if state=="device" and serial.startswith("emulator-"):
            boot_ok,boot=run_command([adb,"-s",serial,"shell","getprop","sys.boot_completed"],10)
            state="Booted" if boot_ok and boot.strip()=="1" else "Booting"
        elif state=="device":
            state="Connected phone"
        rows.append({"serial":serial,"state":state,"details":detail})
    return True,rows

def create_avd(name, device="pixel_2", image="system-images;android-30;google_apis;x86_64"):
    """Create an Android 11 x86_64 AVD from an installed SDK system image."""
    import re
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", name or ""):
        return False,"AVD name must be 1-40 characters: letters, numbers, dot, dash or underscore."
    manager=find_tool("avdmanager")
    if not manager:
        return False,"avdmanager not found. Install Android SDK Command-line Tools."
    if name in list_avds():
        return False,f"An AVD named {name} already exists."
    return run_command([manager,"create","avd","-n",name,"-k",image,"-d",device,"--force"],120)

def device_metrics(serial):
    """Read guest Android memory and uptime metrics for one connected target."""
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    if serial not in connected_devices():return False,"Selected device is not connected."
    ok,mem=run_command([adb,"-s",serial,"shell","cat","/proc/meminfo"],15)
    if not ok:return False,mem or "Unable to read Android memory information."
    values={}
    for line in mem.splitlines():
        parts=line.split()
        if len(parts)>=2 and parts[0].rstrip(":") in {"MemTotal","MemAvailable"}:
            try:values[parts[0].rstrip(":")]=int(parts[1])
            except ValueError:pass
    total=values.get("MemTotal")
    available=values.get("MemAvailable")
    if total is None or available is None:return False,"Android did not provide complete memory metrics."
    used=max(0,total-available)
    uptime_ok,uptime=run_command([adb,"-s",serial,"shell","cat","/proc/uptime"],10)
    uptime_text=uptime.split()[0] if uptime_ok and uptime else "unknown"
    return True,{"serial":serial,"memory_total_mb":round(total/1024),"memory_used_mb":round(used/1024),"memory_available_mb":round(available/1024),"uptime_seconds":uptime_text}


def delete_avd(name):
    """Delete one AVD only when no Android Emulator instance is running."""
    import re
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", name or ""):
        return False,"Invalid AVD name."
    if name not in list_avds():
        return False,f"Unknown AVD: {name}"
    adb=find_tool("adb")
    if adb:
        ok,out=run_command([adb,"devices"],20)
        if ok:
            running=[line.split()[0] for line in out.splitlines()[1:]
                     if len(line.split())>=2 and line.split()[1]=="device"
                     and line.split()[0].startswith("emulator-")]
            if running:
                return False,"Stop all running Android Emulator instances before deleting an AVD."
    manager=find_tool("avdmanager")
    if not manager:
        return False,"avdmanager not found. Install Android SDK Command-line Tools."
    return run_command([manager,"delete","avd","-n",name],120)

def host_metrics():
    """Return Windows host CPU/RAM and Android Emulator process memory usage."""
    try:
        import psutil
    except ImportError:
        return False,"Host monitoring requires psutil. Install project requirements first."
    try:
        cpu=psutil.cpu_percent(interval=0.2)
        memory=psutil.virtual_memory()
        emulators=[]
        for proc in psutil.process_iter(["pid","name","memory_info"]):
            try:
                name=(proc.info.get("name") or "").lower()
                if name in {"emulator.exe","qemu-system-x86_64.exe","qemu-system-i386.exe"}:
                    info=proc.info.get("memory_info")
                    emulators.append({"pid":proc.info["pid"],"name":proc.info.get("name") or "Android Emulator","memory_mb":round(info.rss/(1024*1024)) if info else 0})
            except (psutil.NoSuchProcess,psutil.AccessDenied,psutil.ZombieProcess):
                continue
        emulators.sort(key=lambda item:item["memory_mb"],reverse=True)
        return True,{"cpu_percent":cpu,"memory_total_gb":round(memory.total/(1024**3),2),"memory_used_gb":round(memory.used/(1024**3),2),"memory_percent":memory.percent,"emulators":emulators}
    except Exception as exc:
        return False,f"Unable to read Windows host metrics: {exc}"

def display_size(serial):
    """Return the active Android display size as (width, height)."""
    adb=find_tool("adb")
    if not adb:return False,"ADB not found."
    if serial not in connected_devices():return False,"Selected device is not connected."
    ok,out=run_command([adb,"-s",serial,"shell","wm","size"],10)
    if not ok:return False,out or "Unable to read Android display size."
    import re
    matches=re.findall(r"(?:Physical|Override) size:\s*(\d+)x(\d+)",out)
    if not matches:return False,"Android did not report a display size."
    width,height=(int(v) for v in matches[-1])
    if not (1<=width<=10000 and 1<=height<=10000):return False,"Android returned an invalid display size."
    return True,(width,height)
