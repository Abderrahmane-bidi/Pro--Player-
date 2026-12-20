import unittest
from unittest.mock import patch
from pro_player import input_mapper


class InputMapperTests(unittest.TestCase):
    def test_parses_android_keyevent(self):
        self.assertEqual(input_mapper.parse_action("keyevent:19"),{"type":"keyevent","value":"19"})

    def test_parses_touch_tap(self):
        self.assertEqual(input_mapper.parse_action("tap:640,360"),{"type":"tap","value":"640,360"})

    def test_rejects_invalid_keycode(self):
        with self.assertRaises(ValueError):
            input_mapper.parse_action("keyevent:999")

    def test_rejects_invalid_tap_coordinates(self):
        with self.assertRaises(ValueError):
            input_mapper.parse_action("tap:-1,200")

    @patch("pro_player.input_mapper.sdk.connected_devices",return_value=["emulator-5554"])
    @patch("pro_player.input_mapper.sdk.find_tool",return_value="/fake/adb")
    @patch("pro_player.input_mapper.sdk.run_command",return_value=(True,""))
    def test_dispatches_keyevent_to_selected_emulator(self,command,_tool,_devices):
        ok,_=input_mapper.dispatch_action("emulator-5554","w",{"w":{"type":"keyevent","value":"19"}})
        self.assertTrue(ok)
        self.assertEqual(command.call_args.args[0][-3:],["input","keyevent","19"])

    @patch("pro_player.input_mapper.sdk.connected_devices",return_value=["emulator-5554"])
    @patch("pro_player.input_mapper.sdk.find_tool",return_value="/fake/adb")
    @patch("pro_player.input_mapper.sdk.run_command",return_value=(True,""))
    def test_dispatches_tap_to_selected_emulator(self,command,_tool,_devices):
        ok,_=input_mapper.dispatch_action("emulator-5554","mouse_left",{"mouse_left":{"type":"tap","value":"640,360"}})
        self.assertTrue(ok)
        self.assertEqual(command.call_args.args[0][-4:],["input","tap","640","360"])

    @patch("pro_player.input_mapper.sdk.connected_devices",return_value=["PHONE123"])
    def test_refuses_physical_phone(self,_devices):
        ok,message=input_mapper.dispatch_action("PHONE123","w")
        self.assertFalse(ok)
        self.assertIn("Android Emulator",message)


if __name__ == "__main__":
    unittest.main()
