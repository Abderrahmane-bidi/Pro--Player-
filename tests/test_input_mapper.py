import threading
import time
import unittest
from unittest.mock import patch
from pro_player import input_mapper

class InputMapperTests(unittest.TestCase):
    def test_parses_android_keyevent(self):
        self.assertEqual(input_mapper.parse_action("keyevent:19"), {"type": "keyevent", "value": "19"})

    def test_parses_touch_tap(self):
        self.assertEqual(input_mapper.parse_action("tap:640,360"), {"type": "tap", "value": "640,360"})

    def test_rejects_invalid_keycode(self):
        with self.assertRaises(ValueError):
            input_mapper.parse_action("keyevent:999")

    def test_rejects_invalid_tap_coordinates(self):
        with self.assertRaises(ValueError):
            input_mapper.parse_action("tap:-1,200")

    @patch("pro_player.input_mapper.sdk.connected_devices", return_value=["emulator-5554"])
    @patch("pro_player.input_mapper.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.input_mapper.sdk.run_command", return_value=(True, ""))
    def test_dispatches_keyevent_to_selected_emulator(self, command, _tool, _devices):
        ok, _ = input_mapper.dispatch_action("emulator-5554", "w", {"w": {"type": "keyevent", "value": "19"}})
        self.assertTrue(ok)
        self.assertEqual(command.call_args.args[0][-3:], ["input", "keyevent", "19"])

    @patch("pro_player.input_mapper.sdk.connected_devices", return_value=["emulator-5554"])
    @patch("pro_player.input_mapper.sdk.find_tool", return_value="/fake/adb")
    @patch("pro_player.input_mapper.sdk.run_command", return_value=(True, ""))
    def test_dispatches_tap_to_selected_emulator(self, command, _tool, _devices):
        ok, _ = input_mapper.dispatch_action("emulator-5554", "mouse_left", {"mouse_left": {"type": "tap", "value": "640,360"}})
        self.assertTrue(ok)
        self.assertEqual(command.call_args.args[0][-4:], ["input", "tap", "640", "360"])

    @patch("pro_player.input_mapper.sdk.connected_devices", return_value=["PHONE123"])
    def test_refuses_physical_phone(self, _devices):
        ok, message = input_mapper.dispatch_action("PHONE123", "w")
        self.assertFalse(ok)
        self.assertIn("Android Emulator", message)


    def test_maps_desktop_pointer_to_android_display(self):
        calibration={"left":100,"top":50,"width":800,"height":600}
        self.assertEqual(input_mapper.map_pointer_to_android(500,350,calibration,1600,1200),(800,600))

    def test_pointer_outside_calibrated_window_is_ignored(self):
        calibration={"left":100,"top":50,"width":800,"height":600}
        self.assertIsNone(input_mapper.map_pointer_to_android(99,350,calibration,1600,1200))

    def test_pointer_mapping_clamps_bottom_right_edge(self):
        calibration={"left":100,"top":50,"width":800,"height":600}
        self.assertEqual(input_mapper.map_pointer_to_android(899,649,calibration,1600,1200),(1598,1198))

    def test_rejects_zero_sized_android_display(self):
        calibration={"left":0,"top":0,"width":640,"height":480}
        with self.assertRaises(ValueError):
            input_mapper.map_pointer_to_android(10,10,calibration,0,480)

    def test_repeats_until_key_is_released(self):
        held, stop = threading.Event(), threading.Event()
        calls = []
        held.set()
        worker = threading.Thread(target=input_mapper.repeat_while_held,
                                  args=(held, stop, lambda: calls.append(1), 0.01))
        worker.start()
        time.sleep(0.045)
        held.clear()
        worker.join(timeout=1)
        count = len(calls)
        time.sleep(0.03)
        self.assertFalse(worker.is_alive())
        self.assertGreaterEqual(count, 2)
        self.assertEqual(len(calls), count)

    def test_repeat_stops_when_listener_stops(self):
        held, stop = threading.Event(), threading.Event()
        held.set()
        worker = threading.Thread(target=input_mapper.repeat_while_held,
                                  args=(held, stop, lambda: None, 0.01))
        worker.start()
        time.sleep(0.025)
        stop.set()
        worker.join(timeout=1)
        self.assertFalse(worker.is_alive())

if __name__ == "__main__":
    unittest.main()
