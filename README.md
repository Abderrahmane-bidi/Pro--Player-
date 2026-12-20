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
- Bulk APK installation to all connected Android Emulator instances, with per-instance results; physical phones are excluded.
- Installed-app manager for emulator instances: list third-party packages, launch selected apps and uninstall them after confirmation; physical phones are blocked.
- Connected-device discovery, ADB server restart and basic Android device diagnostics.
- Clean shutdown of a selected emulator instance, with physical devices protected from shutdown.
- Instance monitor showing connected ADB targets, boot state, Android guest RAM usage and uptime.
- Windows performance monitor showing host CPU/RAM and memory used by emulator processes.
- Configurable keyboard/mouse mappings routed to a selected emulator.
- Named game-control profiles can be loaded, saved, customized, imported and exported as JSON, and deleted; the built-in Default profile is protected.
- Keyboard keyevent mappings repeat while the physical key is held and stop on release; the repeat interval is configurable from 40 to 1000 ms. Mouse clicks can be mapped from a manually calibrated Windows desktop rectangle to Android display coordinates.

## Input mapper behavior and limitations
- Held-key movement is approximated by sending repeated discrete Android key events (default interval: 120 ms; configurable from 40 to 1000 ms). It is not a true Android key-down/key-up stream, so some games may not respond like they do to LDPlayer's native keymapping.
- Mouse clicks use the manually entered left/top/width/height of the emulator display area on the Windows desktop. PRO PLAYER reads the Android display size using ADB and scales pointer coordinates into Android pixels. Clicks outside the calibrated rectangle are ignored. If no calibration is saved, the configured fixed tap coordinates are used.
- Global hooks do not suppress Windows input; key presses may also reach the focused Windows application.
- Game compatibility and responsiveness require real Windows PC and in-game testing.
- Named profiles currently store the same seven supported input triggers. They can be shared as versioned PRO PLAYER JSON profile files; game-specific presets are not included yet.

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
Run scripts/build_windows.bat on a Windows PC with Python 3.10+ and an internet connection. The output is created under dist/PRO PLAYER/. The GitHub Actions workflow can also build a Windows ZIP when manually dispatched or when a version tag is pushed. The ZIP packages the desktop frontend only; it does not bundle Android SDK, emulator binaries, Android system images, or a standalone Android engine.

Set ANDROID_SDK_ROOT if the SDK is installed in a non-standard location.

## Limitations
- Emulator launch settings and performance depend on the installed emulator version and host hardware.
- Multi-instance use is limited by available CPU, RAM and GPU resources.
- Bulk APK installation runs sequentially across connected emulator instances and reports each result; it is not a background install queue and does not target physical phones.
- Android runtime and system images are not bundled and remain subject to Google's terms.
- The Windows packaging workflow creates a portable frontend ZIP, not a full installer.
- This development build has not yet been validated on a physical Windows PC. It is not a release-ready LDPlayer replacement.

## Roadmap
1. Validate Windows AVD creation, deletion, launch options and ADB operations on a real PC.
2. Validate mouse calibration against different Windows display scaling settings and add game-specific control profiles.
3. Improve input delivery and compatibility, then test supported games on Windows.
4. Add deeper game controls and test input compatibility on Windows.
5. Build a Windows installer and run compatibility/performance tests.

## Platform scope
PRO PLAYER is being developed for Windows 10/11 only. Linux support and Linux packaging are intentionally out of scope.

## License
Project source is provided under the MIT License. Android Emulator and system images remain subject to their respective Google licenses.