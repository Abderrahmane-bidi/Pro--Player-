# PRO PLAYER
**Version:** 1.0-dev  
**Target runtime:** Android 11 (API 30), x86_64  
**Host operating systems:** Windows 10 and Windows 11 (64-bit) only

PRO PLAYER is a Windows desktop manager for the official Android Emulator. It is not yet a standalone Android virtualization engine or an LDPlayer replacement. The Android system image, emulator, platform tools and supported hardware virtualization must be available on the Windows PC.

## Implemented
- Python/Tkinter desktop interface.
- Android SDK, Emulator and ADB discovery on Windows.
- Create Android 11 (API 30) Google APIs x86_64 AVDs when the matching system image is installed.
- Delete a selected stopped AVD after confirmation; running AVDs are protected.
- Multi-selection and launch of multiple AVDs.
- Per-launch RAM, CPU core, resolution and GPU options.
- Persistent settings stored in the user's Windows profile.
- APK installation with explicit ADB target selection when multiple devices are connected.
- Connected-device discovery, ADB server restart and basic Android device diagnostics.
- Clean shutdown of a selected emulator instance, with physical devices protected from shutdown.
- Instance monitor showing connected ADB targets, boot state, Android guest RAM usage and uptime.
- Windows performance monitor showing host CPU/RAM and memory used by emulator processes.
- Configurable global keyboard/mouse input mappings to Android ADB key events and fixed-coordinate touch taps, with per-emulator selection and explicit start/stop controls.
- Initial mapper sends discrete ADB key events (not continuous held keys); mouse buttons trigger configured fixed screen-coordinate taps. Global hooks do not suppress Windows input. Game compatibility and coordinate calibration still require real-device testing.

## Windows requirements
- Windows 10 or Windows 11, 64-bit.
- Python 3.10+ (for running from source).
- Android SDK Command-line Tools, Android Emulator and Platform-Tools.
- Android 11 (API 30) x86_64 system image and one or more AVDs.
- Hardware virtualization enabled and supported by the PC.

Install **Android 11 (API 30) Google APIs x86_64** and Android SDK Command-line Tools in Android Studio SDK Manager. You can then create an AVD from PRO PLAYER using **Create Android 11 AVD** or use Android Studio Device Manager.

## Run on Windows
    scripts\\run_windows.bat

Or:
    python main.py

## Windows portable build
Run `scripts\\build_windows.bat` on a Windows PC with Python 3.10+ and an internet connection. The output is created under `dist\\PRO PLAYER\\`. The GitHub Actions workflow can also build a Windows ZIP when manually dispatched or when a version tag is pushed. The ZIP packages the desktop frontend only; it does not bundle Android SDK, emulator binaries, Android system images, or a standalone Android engine.

Set `ANDROID_SDK_ROOT` if the SDK is installed in a non-standard location.

## Limitations
- Emulator launch settings and performance depend on the installed emulator version and host hardware.
- Multi-instance use is limited by available CPU, RAM and GPU resources.
- APK installation can target a selected connected device; a separate install queue per instance is not implemented yet.
- Android runtime and system images are not bundled and remain subject to Google's terms.
- The Windows packaging workflow creates a portable frontend ZIP, not a full installer.
- This development build has not yet been validated on a physical Windows PC. It is not a release-ready LDPlayer replacement.

## Roadmap
1. Validate Windows AVD creation, deletion, launch options and ADB operations on a real PC.
2. Add live host CPU/RAM monitoring for emulator processes.
3. Extend keyboard/mouse controls with held-key support, touch calibration, and game-specific profiles.
4. Build a Windows installer and run compatibility/performance tests.

## Platform scope
PRO PLAYER is being developed for Windows 10/11 only. Linux support and Linux packaging are intentionally out of scope.

## License
Project source is provided under the MIT License. Android Emulator and system images remain subject to their respective Google licenses.
