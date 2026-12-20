# PRO PLAYER
**Version:** 1.0-dev  
**Target:** Android 11 (API 30), x86_64  
**Hosts:** Windows 10/11 and Linux

PRO PLAYER is a desktop front end and management layer for the official Android Emulator. It is not yet a standalone Android virtualization engine. The Android system image, emulator, platform tools and hardware-virtualization support must be installed on the host.

## Current development status
- Desktop launcher UI (Python/Tkinter)
- Android SDK / ADB discovery
- List and launch configured Android Virtual Devices (AVDs)
- Install APK files on a running emulator
- Restart ADB and show connected devices
- Windows and Linux helper scripts

## Requirements
- Python 3.10+
- Android SDK Command-line Tools
- Android Emulator
- Android SDK Platform-Tools (ADB)
- An Android 11 (API 30) x86_64 system image and an AVD created from it
- Hardware virtualization enabled and supported by the host

Install Android SDK components with Android Studio's SDK Manager, or the official command-line tools. Create an AVD named `PRO_PLAYER_Android11` using an Android 11 / API 30 x86_64 image.

## Run
```bash
python main.py
```

Windows: run `scripts\\run_windows.bat`.  
Linux: run `bash scripts/run_linux.sh`.

Set `ANDROID_SDK_ROOT` if the SDK is installed in a non-standard location.

## Important
This repository currently contains the launcher and integration layer, not a bundled Android image or a complete emulator runtime. A full distributable package requires obtaining and packaging the official emulator components where licensing permits, building installers, and testing on real Windows and Linux machines. No successful hardware test is claimed yet.

## Roadmap
1. Validate Android 11 AVD startup on Windows and Linux.
2. Add per-instance configuration (RAM, CPU, resolution).
3. Add keyboard mapping editor and game profiles.
4. Add multi-instance manager.
5. Build signed installers and run compatibility tests.

## License
Project source is provided under the MIT License. Android Emulator and Android system images remain subject to their respective Google licenses.
