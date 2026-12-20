@echo off
setlocal
cd /d "%~dp0.."
py -3 -m venv .venv
if errorlevel 1 goto :error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto :error
python -m pip install pyinstaller
if errorlevel 1 goto :error
pyinstaller --noconfirm --clean --windowed --name "PRO PLAYER" main.py
if errorlevel 1 goto :error
echo.
echo Build complete: dist\PRO PLAYER\PRO PLAYER.exe
echo Android SDK and Android Emulator must still be installed separately.
goto :end
:error
echo Build failed. Check the error above.
exit /b 1
:end
endlocal
