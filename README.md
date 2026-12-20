# PRO PLAYER
**Version:** 1.0-dev  
**Target:** Android 11 (API 30), x86_64  
**Hosts:** Windows 10/11 and Linux

PRO PLAYER is a desktop front end and manager for the official Android Emulator. It is not yet a standalone Android virtualization engine. The Android system image, emulator, platform tools and hardware virtualization must be installed on the host.

## Implemented
- Python/Tkinter desktop interface.
- Android SDK, Emulator and ADB discovery.
- Create Android 11 (API 30) Google APIs x86_64 AVDs from the desktop interface when the matching system image is installed.
- Multi-selection and launch of multiple AVDs.
- Per-launch RAM, CPU core, resolution and GPU options.
- Persistent settings stored in the user's home configuration folder.
- APK installation with explicit ADB target selection when multiple devices are connected.
- Connected-device discovery, ADB server restart and basic Android device diagnostics (model, version, API, ABI and memory information).
- Clean shutdown of a selected emulator instance, with physical devices protected from shutdown.
- Instance monitor showing connected ADB targets and emulator boot state.

## Requirements
- Python 3.10+
- Android SDK Command-line Tools, Android Emulator and Platform-Tools
- Android 11 (API 30) x86_64 system image and one or more AVDs
- Supported and enabled hardware virtualization

Install **Android 11 (API 30) Google APIs x86_64** and Android SDK Command-line Tools in SDK Manager. You can then create an AVD from PRO PLAYER using **Create Android 11 AVD** or create one in Android Studio Device Manager.

## Run
    python main.py

Windows: scripts/run_windows.bat  
Linux: bash scripts/run_linux.sh

## Windows portable build
Run `scripts\\build_windows.bat` on a Windows PC with Python 3.10+ and an internet connection. The output is created under `dist\\PRO PLAYER\\`. A GitHub Actions workflow can also build a Windows ZIP: open **Actions → PRO PLAYER Windows package → Run workflow**. This packages the desktop frontend only; it does not include Android SDK, emulator binaries, Android system images, or a standalone Android engine.

Set ANDROID_SDK_ROOT if the SDK is installed in a non-standard location.

## Limitations
- Launch settings are passed to the emulator; behavior depends on emulator version and host hardware.
- Multi-instance use is limited by available CPU, RAM and GPU resources.
- APK installation can target a selected connected device; it does not yet provide a separate file-transfer/install queue per running instance.
- Android runtime and system images are not bundled and remain subject to Google's terms.
- The Windows packaging workflow creates a portable frontend ZIP, not a full installer. It has not yet been validated on a user's PC.
- This development build has not yet been tested on physical Windows or Linux hardware. It is not a release-ready LDPlayer replacement.

## Next roadmap
1. Test launch options and ADB on Windows and Linux.
2. Add live host CPU/RAM monitoring for each emulator process.
3. Add keyboard mapping editor and game profiles.
4. Build installers and run compatibility/performance tests.

## License
Project source is provided under the MIT License. Android Emulator and system images remain subject to their respective Google licenses.
