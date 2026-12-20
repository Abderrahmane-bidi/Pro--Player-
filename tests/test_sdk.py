import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from pro_player import sdk


class EmulatorValidationTests(unittest.TestCase):
    @patch("pro_player.sdk.find_tool", return_value="/fake/emulator")
    @patch("pro_player.sdk.list_avds", return_value=["Pixel_Android_11"])
    def test_rejects_ram_out_of_range(self, _avds, _tool):
        ok, message = sdk.launch_avd("Pixel_Android_11", ram_mb=256)
        self.assertFalse(ok)
        self.assertIn("RAM", message)

    @patch("pro_player.sdk.find_tool", return_value="/fake/emulator")
    @patch("pro_player.sdk.list_avds", return_value=["Pixel_Android_11"])
    def test_rejects_invalid_cpu_count(self, _avds, _tool):
        ok, message = sdk.launch_avd("Pixel_Android_11", cpu_cores=0)
        self.assertFalse(ok)
        self.assertIn("CPU", message)

    @patch("pro_player.sdk.find_tool", return_value="/fake/emulator")
    @patch("pro_player.sdk.list_avds", return_value=["Pixel_Android_11"])
    def test_rejects_unknown_resolution(self, _avds, _tool):
        ok, message = sdk.launch_avd("Pixel_Android_11", resolution="800x600")
        self.assertFalse(ok)
        self.assertIn("resolution", message.lower())

    @patch("pro_player.sdk.find_tool", return_value="/fake/emulator")
    @patch("pro_player.sdk.list_avds", return_value=["Pixel_Android_11"])
    def test_rejects_unknown_gpu_mode(self, _avds, _tool):
        ok, message = sdk.launch_avd("Pixel_Android_11", gpu="unsupported")
        self.assertFalse(ok)
        self.assertIn("GPU", message)

    @patch("pro_player.sdk.find_tool", return_value=None)
    def test_reports_missing_emulator(self, _tool):
        ok, message = sdk.launch_avd("Pixel_Android_11")
        self.assertFalse(ok)
        self.assertIn("not found", message.lower())

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["emulator-5554"])
    @patch("pro_player.sdk.run_command", return_value=(True, "OK"))
    def test_stops_selected_emulator(self, command, _devices, _tool):
        ok, message = sdk.stop_device("emulator-5554")
        self.assertTrue(ok)
        self.assertEqual(message, "OK")
        self.assertEqual(command.call_args.args[0][-2:], ["emu", "kill"])

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["R58PHONE"])
    def test_does_not_stop_physical_phone(self, _devices, _tool):
        ok, message = sdk.stop_device("R58PHONE")
        self.assertFalse(ok)
        self.assertIn("physical phones", message)

    @patch("pro_player.sdk.find_tool", return_value="/fake/avdmanager")
    @patch("pro_player.sdk.list_avds", return_value=[])
    @patch("pro_player.sdk.run_command", return_value=(True, "AVD created"))
    def test_creates_android_11_avd(self, command, _avds, _manager):
        ok, message = sdk.create_avd("PRO_Player")
        self.assertTrue(ok)
        self.assertEqual(message, "AVD created")
        args = command.call_args.args[0]
        self.assertIn("system-images;android-30;google_apis;x86_64", args)

    def test_rejects_unsafe_avd_name(self):
        ok, message = sdk.create_avd("../bad")
        self.assertFalse(ok)
        self.assertIn("AVD name", message)

    @patch("pro_player.sdk.find_tool", return_value=None)
    def test_reports_missing_avdmanager(self, _manager):
        ok, message = sdk.create_avd("PRO_Player")
        self.assertFalse(ok)
        self.assertIn("avdmanager not found", message)

    @patch("pro_player.sdk.find_tool", return_value=None)
    def test_instance_overview_reports_missing_adb(self, _tool):
        ok, result = sdk.device_overview()
        self.assertFalse(ok)
        self.assertIn("ADB not found", result)

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.run_command", side_effect=[(True, "List of devices attached\nemulator-5554 device product:sdk"), (True, "1")])
    def test_instance_overview_detects_booted_emulator(self, _command, _tool):
        ok, rows = sdk.device_overview()
        self.assertTrue(ok)
        self.assertEqual(rows[0]["state"], "Booted")


    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["emulator-5554"])
    @patch("pro_player.sdk.run_command", side_effect=[(True,"MemTotal: 2048000 kB\nMemAvailable: 1024000 kB"),(True,"3600.00 7200.00")])
    def test_device_metrics_reports_android_guest_memory(self, _command, _devices, _tool):
        ok, metrics = sdk.device_metrics("emulator-5554")
        self.assertTrue(ok)
        self.assertEqual(metrics["memory_total_mb"], 2000)
        self.assertEqual(metrics["memory_used_mb"], 1000)
        self.assertEqual(metrics["memory_available_mb"], 1000)
        self.assertEqual(metrics["uptime_seconds"], "3600.00")

    @patch("pro_player.sdk.find_tool", return_value="/fake/avdmanager")
    @patch("pro_player.sdk.list_avds", return_value=["PRO_Player"])
    @patch("pro_player.sdk.run_command", return_value=(True,"AVD deleted"))
    def test_deletes_named_avd(self, command, _avds, _manager):
        ok, message = sdk.delete_avd("PRO_Player")
        self.assertTrue(ok)
        self.assertEqual(message, "AVD deleted")
        self.assertEqual(command.call_args.args[0][-4:], ["delete", "avd", "-n", "PRO_Player"])

    def test_rejects_unsafe_avd_deletion_name(self):
        ok, message = sdk.delete_avd("../other")
        self.assertFalse(ok)
        self.assertIn("Invalid AVD name", message)



    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["emulator-5554","PHONE123","emulator-5556"])
    @patch("pro_player.sdk.run_command", side_effect=[(True,"Success"),(True,"Success")])
    def test_installs_apk_on_all_emulators_only(self, command, _devices, _tool):
        with tempfile.TemporaryDirectory() as tmp:
            apk=Path(tmp)/"demo.apk"
            apk.write_bytes(b"fake apk")
            ok,message=sdk.install_apk_to_all_emulators(apk)
        self.assertTrue(ok)
        self.assertIn("2/2 emulator(s)",message)
        self.assertEqual(command.call_count,2)
        self.assertEqual(command.call_args_list[0].args[0][1:3],["-s","emulator-5554"])
        self.assertEqual(command.call_args_list[1].args[0][1:3],["-s","emulator-5556"])

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["PHONE123"])
    def test_bulk_apk_install_never_targets_physical_phone(self, _devices, _tool):
        with tempfile.TemporaryDirectory() as tmp:
            apk=Path(tmp)/"demo.apk"
            apk.write_bytes(b"fake apk")
            ok,message=sdk.install_apk_to_all_emulators(apk)
        self.assertFalse(ok)
        self.assertIn("No connected Android Emulator",message)

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["emulator-5554","emulator-5556"])
    @patch("pro_player.sdk.run_command", side_effect=[(True,"Success"),(False,"INSTALL_FAILED")])
    def test_bulk_apk_install_reports_partial_failure(self, command, _devices, _tool):
        with tempfile.TemporaryDirectory() as tmp:
            apk=Path(tmp)/"demo.apk"
            apk.write_bytes(b"fake apk")
            ok,message=sdk.install_apk_to_all_emulators(apk)
        self.assertFalse(ok)
        self.assertIn("1/2 emulator(s)",message)
        self.assertIn("emulator-5556: FAILED",message)


    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["emulator-5554"])
    @patch("pro_player.sdk.run_command", return_value=(True,"package:com.example.alpha\\npackage:com.example.beta\\n"))
    def test_lists_installed_third_party_apps(self, command, _devices, _tool):
        ok,packages=sdk.list_installed_apps("emulator-5554")
        self.assertTrue(ok)
        self.assertEqual(packages,["com.example.alpha","com.example.beta"])
        self.assertEqual(command.call_args.args[0][-3:],["list","packages","-3"])

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["PHONE123"])
    def test_app_manager_rejects_physical_phone(self, _devices, _tool):
        ok,message=sdk.list_installed_apps("PHONE123")
        self.assertFalse(ok)
        self.assertIn("physical phones",message)

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["emulator-5554"])
    @patch("pro_player.sdk.run_command", return_value=(True,"Success"))
    def test_launches_installed_app_on_emulator(self, command, _devices, _tool):
        ok,message=sdk.launch_installed_app("emulator-5554","com.example.game")
        self.assertTrue(ok)
        self.assertIn("monkey",command.call_args.args[0])
        self.assertIn("com.example.game",command.call_args.args[0])

    def test_rejects_invalid_package_name_for_launch(self):
        with patch("pro_player.sdk.find_tool",return_value="/fake/adb"), patch("pro_player.sdk.connected_devices",return_value=["emulator-5554"]):
            ok,message=sdk.launch_installed_app("emulator-5554","../bad")
        self.assertFalse(ok)
        self.assertIn("Invalid Android package",message)

    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.connected_devices", return_value=["emulator-5554"])
    @patch("pro_player.sdk.run_command", return_value=(True,"Success"))
    def test_uninstalls_package_from_emulator(self, command, _devices, _tool):
        ok,message=sdk.uninstall_installed_app("emulator-5554","com.example.game")
        self.assertTrue(ok)
        self.assertEqual(command.call_args.args[0][-2:],["uninstall","com.example.game"])

    def test_host_metrics_reports_cpu_ram_and_emulator_process(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        fake=Mock()
        fake.cpu_percent.return_value=12.5
        fake.virtual_memory.return_value=SimpleNamespace(total=8*(1024**3),used=4*(1024**3),percent=50)
        proc=SimpleNamespace(info={"pid":123,"name":"emulator.exe","memory_info":SimpleNamespace(rss=512*(1024**2))})
        fake.process_iter.return_value=[proc]
        with patch.dict("sys.modules",{"psutil":fake}):
            ok,result=sdk.host_metrics()
        self.assertTrue(ok)
        self.assertEqual(result["cpu_percent"],12.5)
        self.assertEqual(result["memory_total_gb"],8)
        self.assertEqual(result["emulators"][0]["pid"],123)


    @patch("pro_player.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.sdk.list_avds", return_value=["PRO_Player"])
    @patch("pro_player.sdk.run_command", return_value=(True,"List of devices attached\nemulator-5554 device"))
    def test_refuses_avd_deletion_while_an_emulator_is_running(self, command, _avds, _tool):
        ok,message=sdk.delete_avd("PRO_Player")
        self.assertFalse(ok)
        self.assertIn("Stop all running",message)
        command.assert_called_once()

if __name__ == "__main__":
    unittest.main()
