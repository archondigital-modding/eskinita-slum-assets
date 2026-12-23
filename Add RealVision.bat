@echo off
rem Double-click me, or drag the RealVision Decals folder onto me.
if "%~1"=="" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0AssetKit\realvision\add_realvision.ps1"
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0AssetKit\realvision\add_realvision.ps1" -Pack "%~1"
)
pause
