"""PRO PLAYER desktop interface."""
from __future__ import annotations

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from . import __version__
from . import sdk


class ProPlayerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(f"PRO PLAYER {__version__}")
        self.root.geometry("820x560")
        self.root.minsize(680, 460)
        self.root.configure(bg="#0b1220")
        self._style()
        self._build()
        self.refresh_avds()

    def _style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#0b1220")
        style.configure("TLabel", background="#0b1220", foreground="#e8eefc")
        style.configure("Title.TLabel", font=("Segoe UI", 23, "bold"), foreground="#68a9ff")
        style.configure("Sub.TLabel", foreground="#aab8d0")
        style.configure("TButton", padding=9)
        style.configure("Accent.TButton", background="#1769d2", foreground="white")
        style.configure("TCombobox", padding=7)

    def _build(self) -> None:
        outer = ttk.Frame(self.root, padding=22)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="PRO PLAYER", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            outer, text="Android emulator manager • Android 11 • x86_64",
            style="Sub.TLabel"
        ).pack(anchor="w", pady=(2, 18))

        sdk_path = sdk.find_sdk()
        sdk_text = str(sdk_path) if sdk_path else "Android SDK not detected"
        ttk.Label(outer, text=f"SDK: {sdk_text}", style="Sub.TLabel").pack(anchor="w", pady=(0, 14))

        panel = ttk.LabelFrame(outer, text="Virtual devices", padding=14)
        panel.pack(fill="x")
        row = ttk.Frame(panel)
        row.pack(fill="x")
        self.avd_var = tk.StringVar()
        self.avd_box = ttk.Combobox(row, textvariable=self.avd_var, state="readonly")
        self.avd_box.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(row, text="Refresh", command=self.refresh_avds).pack(side="left")
        ttk.Button(row, text="Launch emulator", style="Accent.TButton", command=self.launch).pack(side="left", padx=(8, 0))

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=16)
        ttk.Button(actions, text="Install APK", command=self.choose_apk).pack(side="left")
        ttk.Button(actions, text="Show ADB devices", command=self.show_devices).pack(side="left", padx=8)
        ttk.Button(actions, text="Restart ADB", command=self.restart_adb).pack(side="left")

        ttk.Label(outer, text="Activity log").pack(anchor="w", pady=(6, 5))
        self.log = tk.Text(
            outer, height=12, bg="#101c30", fg="#dce8ff",
            insertbackground="white", relief="flat", wrap="word"
        )
        self.log.pack(fill="both", expand=True)
        self.write("PRO PLAYER started. Select an AVD to launch.")
        self.write("If no devices appear, install Android Emulator + an Android 11 x86_64 image.")

    def write(self, message: str) -> None:
        self.log.insert("end", message + "\n")
        self.log.see("end")

    def refresh_avds(self) -> None:
        names = sdk.list_avds()
        self.avd_box["values"] = names
        if names:
            self.avd_var.set(names[0])
            self.write(f"Found {len(names)} virtual device(s).")
        else:
            self.avd_var.set("")
            self.write("No AVD found. Create one in Android Studio Device Manager.")

    def _background(self, label: str, task) -> None:
        self.write(label)
        def worker():
            result = task()
            ok, output = result
            self.root.after(0, lambda: self.write(("OK: " if ok else "ERROR: ") + (output or "Done.")))
        threading.Thread(target=worker, daemon=True).start()

    def launch(self) -> None:
        name = self.avd_var.get()
        if not name:
            messagebox.showwarning("No virtual device", "Create or select an Android Virtual Device first.")
            return
        self._background(f"Launching {name}...", lambda: sdk.launch_avd(name))

    def choose_apk(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Android APK", filetypes=[("Android package", "*.apk")]
        )
        if path:
            self._background(f"Installing {path}...", lambda: sdk.install_apk(path))

    def show_devices(self) -> None:
        self.write("ADB devices:\n" + sdk.adb_devices())

    def restart_adb(self) -> None:
        self._background("Restarting ADB server...", sdk.restart_adb)


def main() -> None:
    root = tk.Tk()
    ProPlayerApp(root)
    root.mainloop()
