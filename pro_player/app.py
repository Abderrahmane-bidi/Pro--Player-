"""PRO PLAYER desktop interface."""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import filedialog,messagebox,ttk
from . import __version__,sdk
from .config import load_settings,save_settings

class ProPlayerApp:
    def __init__(self,root):
        self.root=root
        root.title(f"PRO PLAYER {__version__}")
        root.geometry("900x700");root.minsize(720,580);root.configure(bg="#0b1220")
        self.settings=load_settings();self._style();self._build();self.refresh_avds()
    def _style(self):
        s=ttk.Style();s.theme_use("clam")
        s.configure("TFrame",background="#0b1220")
        s.configure("TLabel",background="#0b1220",foreground="#e8eefc")
        s.configure("Title.TLabel",font=("Segoe UI",23,"bold"),foreground="#68a9ff")
        s.configure("Sub.TLabel",foreground="#aab8d0")
        s.configure("TButton",padding=8);s.configure("Accent.TButton",background="#1769d2",foreground="white")
        s.configure("TLabelframe",background="#0b1220",foreground="#dce8ff")
        s.configure("TLabelframe.Label",background="#0b1220",foreground="#68a9ff")
    def _field(self,parent,label,var,values,row,col):
        f=ttk.Frame(parent);f.grid(row=row,column=col,padx=6,pady=5,sticky="ew")
        ttk.Label(f,text=label).pack(anchor="w")
        ttk.Combobox(f,textvariable=var,values=values,state="readonly",width=13).pack(fill="x")
        parent.columnconfigure(col,weight=1)
    def _build(self):
        outer=ttk.Frame(self.root,padding=20);outer.pack(fill="both",expand=True)
        ttk.Label(outer,text="PRO PLAYER",style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer,text="Android 11 • x86_64 • Windows 10/11 only",style="Sub.TLabel").pack(anchor="w",pady=(2,12))
        ttk.Label(outer,text=f"SDK: {sdk.find_sdk() or 'Android SDK not detected'}",style="Sub.TLabel").pack(anchor="w",pady=(0,10))
        box=ttk.LabelFrame(outer,text="Virtual devices — select one or more",padding=10);box.pack(fill="x")
        self.avd_list=tk.Listbox(box,height=4,selectmode=tk.EXTENDED,bg="#101c30",fg="#e8eefc",selectbackground="#1769d2",relief="flat",highlightthickness=0,exportselection=False)
        self.avd_list.pack(side="left",fill="x",expand=True)
        side=ttk.Frame(box);side.pack(side="left",padx=(10,0),fill="y")
        ttk.Button(side,text="Refresh",command=self.refresh_avds).pack(fill="x",pady=2)
        ttk.Button(side,text="Create Android 11 AVD",command=self.create_avd_dialog).pack(fill="x",pady=2)
        ttk.Button(side,text="Delete selected AVD",command=self.delete_selected_avd).pack(fill="x",pady=2)
        ttk.Button(side,text="Launch selected",style="Accent.TButton",command=self.launch_selected).pack(fill="x",pady=2)
        panel=ttk.LabelFrame(outer,text="Instance settings",padding=10);panel.pack(fill="x",pady=12)
        self.ram=tk.StringVar(value=str(self.settings["ram_mb"]));self.cpu=tk.StringVar(value=str(self.settings["cpu_cores"]))
        self.res=tk.StringVar(value=self.settings["resolution"]);self.gpu=tk.StringVar(value=self.settings["gpu"])
        self._field(panel,"RAM (MB)",self.ram,["1024","1536","2048","3072","4096","6144","8192"],0,0)
        self._field(panel,"CPU cores",self.cpu,["1","2","3","4","6","8"],0,2)
        self._field(panel,"Resolution",self.res,["960x540","1280x720","1600x900","1920x1080"],1,0)
        self._field(panel,"GPU mode",self.gpu,["auto","host","swiftshader"],1,2)
        ttk.Button(panel,text="Save settings",command=self.save_preferences).grid(row=1,column=4,padx=8,pady=5,sticky="ew")
        actions=ttk.Frame(outer);actions.pack(fill="x",pady=(0,10))
        ttk.Button(actions,text="Install APK",command=self.choose_apk).pack(side="left")
        ttk.Button(actions,text="Install APK to all emulators",command=self.choose_apk_all).pack(side="left",padx=8)
        ttk.Button(actions,text="App manager",command=self.open_app_manager).pack(side="left",padx=8)
        ttk.Button(actions,text="ADB devices",command=self.show_devices).pack(side="left",padx=8)
        ttk.Button(actions,text="Restart ADB",command=self.restart_adb).pack(side="left")
        ttk.Button(actions,text="Instance monitor",command=self.open_instance_monitor).pack(side="left",padx=8)
        ttk.Button(actions,text="PC performance",command=self.open_host_monitor).pack(side="left",padx=8)
        ttk.Button(actions,text="Keyboard & mouse",command=self.open_input_mapper).pack(side="left",padx=8)
        target=ttk.Frame(outer);target.pack(fill="x",pady=(0,8))
        ttk.Label(target,text="APK target device:").pack(side="left")
        self.target_var=tk.StringVar()
        self.target_box=ttk.Combobox(target,textvariable=self.target_var,state="readonly",width=28)
        self.target_box.pack(side="left",padx=8)
        ttk.Button(target,text="Refresh devices",command=self.refresh_devices).pack(side="left")
        ttk.Button(target,text="Device info",command=self.show_device_info).pack(side="left",padx=6)
        ttk.Button(target,text="Stop emulator",command=self.stop_selected_device).pack(side="left",padx=6)
        ttk.Label(outer,text="Activity log").pack(anchor="w",pady=(4,5))
        self.log=tk.Text(outer,height=10,bg="#101c30",fg="#dce8ff",insertbackground="white",relief="flat",wrap="word")
        self.log.pack(fill="both",expand=True)
        self.write("PRO PLAYER ready. Select one or more AVDs.")
        self.write("Performance depends on host hardware and virtualization support.")
        self.refresh_devices()
    def write(self,msg):
        self.log.insert("end",msg+"\n");self.log.see("end")
    def refresh_avds(self):
        names=sdk.list_avds();self.avd_list.delete(0,"end")
        for n in names:self.avd_list.insert("end",n)
        if names:self.avd_list.selection_set(0);self.write(f"Found {len(names)} AVD(s).")
        else:self.write("No AVD found. Create Android 11 x86_64 AVDs in Android Studio Device Manager.")
    def delete_selected_avd(self):
        ids=self.avd_list.curselection()
        if len(ids)!=1:
            messagebox.showwarning("Select one AVD","Select exactly one virtual device to delete.")
            return
        name=self.avd_list.get(ids[0])
        if not messagebox.askyesno("Delete virtual device",f"Delete AVD '{name}' and its local virtual-device data? This cannot be undone."):
            return
        def task():
            result=sdk.delete_avd(name)
            if result[0]:
                self.root.after(0,self.refresh_avds)
            return result
        self.background(f"Deleting AVD {name}...",task)
    def create_avd_dialog(self):
        win=tk.Toplevel(self.root)
        win.title("Create Android 11 virtual device")
        win.geometry("430x230")
        win.configure(bg="#0b1220")
        ttk.Label(win,text="New virtual device",style="Title.TLabel").pack(anchor="w",padx=16,pady=(16,8))
        ttk.Label(win,text="AVD name").pack(anchor="w",padx=16)
        name_var=tk.StringVar(value="PRO_Player_Android_11")
        entry=ttk.Entry(win,textvariable=name_var,width=38)
        entry.pack(fill="x",padx=16,pady=6)
        ttk.Label(win,text="Image: Android 11 • Google APIs • x86_64",style="Sub.TLabel").pack(anchor="w",padx=16,pady=4)
        ttk.Label(win,text="Install this system image in SDK Manager first.",style="Sub.TLabel").pack(anchor="w",padx=16)
        def create():
            name=name_var.get().strip()
            if not name:
                messagebox.showwarning("AVD name","Enter a device name.",parent=win)
                return
            win.destroy()
            def task():
                result=sdk.create_avd(name)
                if result[0]:
                    self.root.after(0,self.refresh_avds)
                return result
            self.background(f"Creating Android 11 AVD {name}...",task)
        ttk.Button(win,text="Create AVD",style="Accent.TButton",command=create).pack(anchor="e",padx=16,pady=14)
        entry.focus_set()
    def options(self):
        return {"ram_mb":int(self.ram.get()),"cpu_cores":int(self.cpu.get()),"resolution":self.res.get(),"gpu":self.gpu.get()}
    def save_preferences(self):
        try:
            self.settings=self.options();save_settings(self.settings);self.write("Settings saved.")
        except (ValueError,OSError) as e:messagebox.showerror("Invalid settings",str(e))
    def background(self,label,task):
        self.write(label)
        def worker():
            try:ok,out=task()
            except Exception as e:ok,out=False,str(e)
            self.root.after(0,lambda:self.write(("OK: " if ok else "ERROR: ")+(out or "Done.")))
        threading.Thread(target=worker,daemon=True).start()
    def launch_selected(self):
        ids=self.avd_list.curselection()
        if not ids:messagebox.showwarning("No AVD","Select at least one virtual device.");return
        try:opts=self.options();save_settings(opts)
        except (ValueError,OSError) as e:messagebox.showerror("Invalid settings",str(e));return
        for i in ids:
            name=self.avd_list.get(i)
            self.background(f"Launching {name}...",lambda n=name:sdk.launch_avd(n,**opts))
    def choose_apk(self):
        p=filedialog.askopenfilename(title="Select Android APK",filetypes=[("Android package","*.apk")])
        if p:
            serial=self.target_var.get() or None
            self.background(f"Installing APK on {serial or 'connected device'}...",lambda:sdk.install_apk(p,serial))
    def choose_apk_all(self):
        p=filedialog.askopenfilename(title="Select APK for all connected emulators",filetypes=[("Android package","*.apk")])
        if not p:return
        targets=[serial for serial in sdk.connected_devices() if serial.startswith("emulator-")]
        if not targets:
            messagebox.showwarning("No emulators","Start at least one Android Emulator instance first.")
            return
        if not messagebox.askyesno("Install on all emulators",f"Install this APK on {len(targets)} connected emulator(s)?\\n\\n"+", ".join(targets)):
            return
        self.background(f"Installing APK on {len(targets)} emulator(s)...",lambda:sdk.install_apk_to_all_emulators(p))

    def refresh_devices(self):
        devices=sdk.connected_devices()
        self.target_box["values"]=devices
        current=self.target_var.get()
        if current in devices:
            self.target_var.set(current)
        elif devices:
            self.target_var.set(devices[0])
        else:
            self.target_var.set("")
        self.write(f"ADB refresh: {len(devices)} connected device(s).")


    def open_app_manager(self):
        win=tk.Toplevel(self.root)
        win.title("PRO PLAYER — Android app manager")
        win.geometry("650x470")
        win.configure(bg="#0b1220")
        ttk.Label(win,text="Installed Android apps",style="Title.TLabel").pack(anchor="w",padx=14,pady=(12,4))
        ttk.Label(win,text="Manage third-party apps on emulator instances only. Physical phones are excluded.",style="Sub.TLabel",wraplength=600).pack(anchor="w",padx=14,pady=(0,8))
        row=ttk.Frame(win);row.pack(fill="x",padx=14,pady=5)
        ttk.Label(row,text="Target emulator").pack(side="left")
        emulator_ids=[x for x in sdk.connected_devices() if x.startswith("emulator-")]
        initial=self.target_var.get() if self.target_var.get() in emulator_ids else (emulator_ids[0] if emulator_ids else "")
        target=tk.StringVar(value=initial)
        combo=ttk.Combobox(row,textvariable=target,values=emulator_ids,state="readonly",width=24)
        combo.pack(side="left",padx=8)
        status=tk.StringVar(value="Choose a connected emulator and refresh.")
        ttk.Label(win,textvariable=status,style="Sub.TLabel").pack(anchor="w",padx=14,pady=4)
        table=ttk.Treeview(win,columns=("package",),show="headings",height=13)
        table.heading("package",text="Android package name")
        table.column("package",width=570)
        table.pack(fill="both",expand=True,padx=14,pady=8)
        def refresh():
            serial=target.get()
            if not serial:
                status.set("No connected emulator found. Start an AVD first.")
                return
            status.set("Reading installed apps...")
            for item in table.get_children():table.delete(item)
            def task():
                ok,result=sdk.list_installed_apps(serial)
                def update():
                    if not ok:
                        status.set(str(result));return
                    for package in result:table.insert("","end",values=(package,))
                    status.set(f"{len(result)} third-party app(s) found on {serial}.")
                self.root.after(0,update)
                return ok,f"App list refreshed for {serial}" if ok else result
            self.background("Loading installed Android apps...",task)
        def selected_package():
            chosen=table.selection()
            if not chosen:
                messagebox.showinfo("Select an app","Select an app from the list first.",parent=win)
                return None
            return table.item(chosen[0],"values")[0]
        def launch():
            package=selected_package()
            if not package:return
            serial=target.get()
            self.background(f"Launching {package} on {serial}...",lambda:sdk.launch_installed_app(serial,package))
        def uninstall():
            package=selected_package()
            if not package:return
            serial=target.get()
            if not messagebox.askyesno("Uninstall app",f"Uninstall {package} from {serial}?\\nThis removes the app from this emulator.",parent=win):return
            def task():
                result=sdk.uninstall_installed_app(serial,package)
                if result[0]:self.root.after(0,refresh)
                return result
            self.background(f"Uninstalling {package}...",task)
        controls=ttk.Frame(win);controls.pack(fill="x",padx=14,pady=(0,12))
        ttk.Button(controls,text="Refresh apps",command=refresh).pack(side="left")
        ttk.Button(controls,text="Launch selected",style="Accent.TButton",command=launch).pack(side="left",padx=8)
        ttk.Button(controls,text="Uninstall selected",command=uninstall).pack(side="left")
        combo.bind("<<ComboboxSelected>>",lambda _event:refresh())
        if emulator_ids:refresh()

    def open_input_mapper(self):
        from . import input_mapper
        win=tk.Toplevel(self.root)
        win.title("PRO PLAYER — Keyboard & mouse")
        win.geometry("680x620")
        win.configure(bg="#0b1220")
        ttk.Label(win,text="Game controls",style="Title.TLabel").pack(anchor="w",padx=16,pady=(14,4))
        ttk.Label(win,text="Global input mapping • ADB keyevents are discrete presses; tap coordinates use Android screen pixels. Host input is not blocked.",style="Sub.TLabel",wraplength=580).pack(anchor="w",padx=16,pady=(0,10))
        target=tk.StringVar(value=self.target_var.get())
        row=ttk.Frame(win);row.pack(fill="x",padx=16,pady=4)
        ttk.Label(row,text="Target emulator").pack(side="left")
        target_box=ttk.Combobox(row,textvariable=target,values=sdk.connected_devices(),state="readonly",width=24)
        target_box.pack(side="left",padx=8)
        profile_row=ttk.Frame(win);profile_row.pack(fill="x",padx=16,pady=4)
        ttk.Label(profile_row,text="Game profile").pack(side="left")
        profile_name=tk.StringVar(value="Default")
        profile_box=ttk.Combobox(profile_row,textvariable=profile_name,values=input_mapper.list_game_profiles(),width=22)
        profile_box.pack(side="left",padx=8)
        speed_row=ttk.Frame(win);speed_row.pack(fill="x",padx=16,pady=4)
        ttk.Label(speed_row,text="Key repeat interval (ms)").pack(side="left")
        repeat_ms=tk.StringVar(value="120")
        ttk.Entry(speed_row,textvariable=repeat_ms,width=8).pack(side="left",padx=8)
        ttk.Label(speed_row,text="40-1000 ms; lower is faster",style="Sub.TLabel").pack(side="left")
        try:
            profile=input_mapper.load_game_profile(profile_name.get())
        except ValueError:
            profile=input_mapper.load_profile()
        vars={}
        grid=ttk.LabelFrame(win,text="Mapping rules",padding=10);grid.pack(fill="x",padx=16,pady=8)
        ttk.Label(grid,text="Input").grid(row=0,column=0,sticky="w",padx=5)
        ttk.Label(grid,text="Action (keyevent:19 or tap:640,360)").grid(row=0,column=1,sticky="w",padx=5)
        triggers=[("w","W"),("a","A"),("s","S"),("d","D"),("space","Space"),("mouse_left","Mouse left"),("mouse_right","Mouse right")]
        for index,(trigger,label) in enumerate(triggers,1):
            ttk.Label(grid,text=label).grid(row=index,column=0,sticky="w",padx=5,pady=3)
            action=profile.get(trigger,{"type":"keyevent","value":"19"})
            value=f'{action["type"]}:{action["value"]}'
            var=tk.StringVar(value=value);vars[trigger]=var
            ttk.Entry(grid,textvariable=var,width=34).grid(row=index,column=1,sticky="ew",padx=5,pady=3)
        grid.columnconfigure(1,weight=1)
        saved_calibration=input_mapper.load_mouse_calibration()
        calibration=saved_calibration or {"left":0,"top":0,"width":640,"height":480}
        calibration_saved={"value":saved_calibration is not None}
        cal_box=ttk.LabelFrame(win,text="Mouse calibration — emulator display rectangle on Windows desktop",padding=8)
        cal_box.pack(fill="x",padx=16,pady=6)
        cal_vars={}
        for col,(key,label) in enumerate((("left","Left"),("top","Top"),("width","Width"),("height","Height"))):
            ttk.Label(cal_box,text=label).grid(row=0,column=col,sticky="w",padx=4)
            var=tk.StringVar(value=str(calibration[key]))
            cal_vars[key]=var
            ttk.Entry(cal_box,textvariable=var,width=9).grid(row=1,column=col,padx=4,pady=3)
        ttk.Label(win,text="Enter the emulator display area in Windows desktop pixels (not the outer title bar). Leave calibration unused to keep fixed tap coordinates.",style="Sub.TLabel",wraplength=580).pack(anchor="w",padx=18)
        def save_calibration():
            try:
                result=input_mapper.save_mouse_calibration(*(int(cal_vars[k].get().strip()) for k in ("left","top","width","height")))
                calibration_saved["value"]=True
                status.set("Mouse calibration saved: "+str(result))
                return result
            except (ValueError,OSError) as exc:
                messagebox.showerror("Mouse calibration",str(exc),parent=win)
                return None
        ttk.Button(win,text="Save mouse calibration",command=save_calibration).pack(anchor="e",padx=18,pady=4)
        status=tk.StringVar(value="Mapping is inactive.")
        ttk.Label(win,textvariable=status,wraplength=570).pack(anchor="w",padx=16,pady=8)
        active={"listener":None}
        def collect():
            result={}
            for trigger,var in vars.items():
                try:
                    result[trigger]=input_mapper.parse_action(var.get())
                except ValueError as exc:
                    raise ValueError(trigger.upper()+": "+str(exc))
            return result
        def load_named_profile():
            if active["listener"] is not None:
                messagebox.showwarning("Stop mapping","Stop the active mapper before changing profiles.",parent=win)
                return
            try:
                loaded=input_mapper.load_game_profile(profile_name.get())
                for trigger,var in vars.items():
                    action=loaded[trigger]
                    var.set(f'{action["type"]}:{action["value"]}')
                status.set("Loaded game profile: "+profile_name.get())
            except (ValueError,OSError) as exc:
                messagebox.showerror("Game profile",str(exc),parent=win)

        def save():
            try:
                mapping=collect()
                names=input_mapper.save_game_profile(profile_name.get(),mapping)
                input_mapper.save_profile(mapping)
                profile_box["values"]=names
                status.set("Saved game profile: "+profile_name.get())
                return mapping
            except (ValueError,OSError) as exc:
                messagebox.showerror("Invalid mapping or profile name",str(exc),parent=win)
                return None

        def export_named_profile():
            name=profile_name.get().strip()
            try:
                path=filedialog.asksaveasfilename(parent=win,title="Export game profile",defaultextension=".json",initialfile=name+".proplayer.json",filetypes=[("PRO PLAYER profile","*.json")])
                if not path:return
                input_mapper.export_game_profile(name,path)
                status.set("Exported profile to "+path)
            except (ValueError,OSError) as exc:
                messagebox.showerror("Export profile",str(exc),parent=win)

        def import_named_profile():
            path=filedialog.askopenfilename(parent=win,title="Import game profile",filetypes=[("PRO PLAYER profile","*.json"),("JSON files","*.json")])
            if not path:return
            try:
                requested=profile_name.get().strip()
                imported,names=input_mapper.import_game_profile(path,None if requested=="Default" else requested)
                profile_box["values"]=names
                profile_name.set(imported)
                load_named_profile()
                status.set("Imported profile: "+imported)
            except (ValueError,OSError) as exc:
                messagebox.showerror("Import profile",str(exc),parent=win)

        def delete_named_profile():
            name=profile_name.get().strip()
            if name=="Default":
                messagebox.showinfo("Default profile","The Default profile is protected.",parent=win)
                return
            if not messagebox.askyesno("Delete profile",f"Delete game profile '{name}'?",parent=win):
                return
            try:
                names=input_mapper.delete_game_profile(name)
                profile_box["values"]=names
                profile_name.set("Default")
                load_named_profile()
                status.set("Deleted profile: "+name)
            except (ValueError,OSError) as exc:
                messagebox.showerror("Delete profile",str(exc),parent=win)
        def start():
            if active["listener"] is not None:
                status.set("Input mapping is already active.")
                return
            serial=target.get().strip()
            if not serial or not serial.startswith("emulator-"):
                messagebox.showwarning("Choose emulator","Select a connected Android Emulator instance.",parent=win)
                return
            mapping=save()
            if mapping is None:return
            try:
                interval_ms=int(repeat_ms.get().strip())
                if not 40 <= interval_ms <= 1000:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Repeat interval","Enter a value from 40 to 1000 milliseconds.",parent=win)
                return
            try:
                cal_values={k:int(cal_vars[k].get().strip()) for k in ("left","top","width","height")}
                if calibration_saved["value"]:
                    calibration_data=input_mapper.save_mouse_calibration(cal_values["left"],cal_values["top"],cal_values["width"],cal_values["height"])
                else:
                    calibration_data=None
            except (ValueError,OSError) as exc:
                messagebox.showerror("Mouse calibration",str(exc),parent=win)
                return
            ok,result=input_mapper.start_listener(serial,mapping,interval_ms/1000.0,calibration_data)
            if not ok:
                status.set(str(result))
                return
            active["listener"]=result
            status.set("ACTIVE for "+serial+". Keyboard and mouse inputs are sent to Android. Stop mapping before editing.")
        def stop():
            listener=active["listener"]
            if listener is not None:
                listener.stop()
                active["listener"]=None
            status.set("Mapping stopped.")
        ttk.Button(profile_row,text="Load",command=load_named_profile).pack(side="left")
        ttk.Button(profile_row,text="Import",command=import_named_profile).pack(side="left",padx=3)
        ttk.Button(profile_row,text="Export",command=export_named_profile).pack(side="left",padx=3)
        ttk.Button(profile_row,text="Delete",command=delete_named_profile).pack(side="left",padx=3)
        buttons=ttk.Frame(win);buttons.pack(fill="x",padx=16,pady=12)
        ttk.Button(buttons,text="Save profile",command=save).pack(side="left")
        ttk.Button(buttons,text="Start mapping",style="Accent.TButton",command=start).pack(side="left",padx=8)
        ttk.Button(buttons,text="Stop mapping",command=stop).pack(side="left")
        win.protocol("WM_DELETE_WINDOW",lambda:(stop(),win.destroy()))

    def open_host_monitor(self):
        win=tk.Toplevel(self.root)
        win.title("PRO PLAYER — Windows performance")
        win.geometry("620x390")
        win.configure(bg="#0b1220")
        ttk.Label(win,text="Windows host performance",style="Title.TLabel").pack(anchor="w",padx=14,pady=12)
        summary=tk.StringVar(value="Press Refresh to read PC performance.")
        ttk.Label(win,textvariable=summary,justify="left").pack(anchor="w",padx=16,pady=8)
        ttk.Label(win,text="Android Emulator processes").pack(anchor="w",padx=16,pady=(8,4))
        table=ttk.Treeview(win,columns=("pid","process","memory"),show="headings",height=8)
        for col,label,width in [("pid","PID",90),("process","Process",300),("memory","RAM (MB)",120)]:
            table.heading(col,text=label)
            table.column(col,width=width)
        table.pack(fill="both",expand=True,padx=14,pady=6)
        def refresh():
            def task():
                ok,result=sdk.host_metrics()
                def update():
                    if not ok:
                        summary.set(str(result))
                        return
                    cpu=result["cpu_percent"]
                    used=result["memory_used_gb"]
                    total=result["memory_total_gb"]
                    percent=result["memory_percent"]
                    summary.set("CPU: "+str(cpu)+"%    RAM: "+str(used)+" / "+str(total)+" GB ("+str(percent)+"%)")
                    for item in table.get_children():
                        table.delete(item)
                    for proc in result["emulators"]:
                        table.insert("", "end", values=(proc["pid"],proc["name"],proc["memory_mb"]))
                    if not result["emulators"]:
                        table.insert("", "end", values=("-", "No emulator process detected", "-"))
                self.root.after(0,update)
                return ok,"Windows performance refreshed" if ok else result
            self.background("Reading Windows host performance...",task)
        ttk.Button(win,text="Refresh",command=refresh).pack(anchor="e",padx=14,pady=10)
        refresh()

    def open_instance_monitor(self):
        win=tk.Toplevel(self.root)
        win.title("PRO PLAYER — Instance monitor")
        win.geometry("680x360")
        win.configure(bg="#0b1220")
        ttk.Label(win,text="Connected Android instances",style="Title.TLabel").pack(anchor="w",padx=14,pady=12)
        columns=("serial","state","details","memory","uptime")
        table=ttk.Treeview(win,columns=columns,show="headings",height=10)
        for column,label,width in [
            ("serial","ADB serial",120),("state","State",90),
            ("details","Device details",210),("memory","Android RAM",120),
            ("uptime","Uptime (s)",90)
        ]:
            table.heading(column,text=label)
            table.column(column,width=width)
        table.pack(fill="both",expand=True,padx=14,pady=6)
        def refresh():
            for item in table.get_children():
                table.delete(item)
            def task():
                ok,rows=sdk.device_overview()
                def update():
                    if not ok:
                        self.write("Monitor error: "+str(rows))
                        return
                    for row in rows:
                        metrics_ok,metrics=sdk.device_metrics(row["serial"]) if row["state"]=="Booted" or row["state"]=="Connected phone" else (False,{})
                        if metrics_ok:
                            memory=f'{metrics["memory_used_mb"]} / {metrics["memory_total_mb"]} MB'
                            uptime=metrics["uptime_seconds"]
                        else:
                            memory="—";uptime="—"
                        table.insert("", "end", values=(row["serial"],row["state"],row["details"],memory,uptime))
                    self.write(f"Instance monitor refreshed: {len(rows)} target(s). RAM/uptime values are from Android guest systems.")
                self.root.after(0,update)
                return ok,f"{len(rows) if ok else rows} monitor result"
            self.background("Refreshing instance monitor...",task)
        ttk.Button(win,text="Refresh status",command=refresh).pack(anchor="e",padx=14,pady=10)
        refresh()
    def show_devices(self):
        self.write("ADB devices:\n"+sdk.adb_devices())
        self.refresh_devices()
    def show_device_info(self):
        serial=self.target_var.get()
        if not serial:
            messagebox.showwarning("No device","Connect or start an Android emulator first.")
            return
        self.background(f"Reading device information: {serial}",lambda:sdk.device_status(serial))
    def stop_selected_device(self):
        serial=self.target_var.get()
        if not serial:
            messagebox.showwarning("No device","Select a connected emulator first.")
            return
        if not serial.startswith("emulator-"):
            messagebox.showwarning("Physical device","This action only stops emulator instances, not physical phones.")
            return
        if messagebox.askyesno("Stop emulator",f"Shut down {serial}?"):
            def task():
                result=sdk.stop_device(serial)
                self.root.after(1500,self.refresh_devices)
                return result
            self.background(f"Stopping {serial}...",task)
    def restart_adb(self):
        def task():
            result=sdk.restart_adb()
            self.root.after(0,self.refresh_devices)
            return result
        self.background("Restarting ADB...",task)

def main():
    root=tk.Tk();ProPlayerApp(root);root.mainloop()
