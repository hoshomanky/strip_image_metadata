@echo off
setlocal

where pyinstaller >nul 2>nul
if errorlevel 1 (
  echo PyInstaller is not installed.
  echo Install it with: pip install pyinstaller
  exit /b 1
)

pyinstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name strip_image_metadata_gui ^
  scripts\strip_image_metadata_gui.py

if errorlevel 1 (
  echo Build failed.
  exit /b 1
)

echo.
echo Build complete: dist\strip_image_metadata_gui.exe
endlocal
