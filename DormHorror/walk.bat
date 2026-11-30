@echo off
rem Walk: game window without editor. Close with Alt+F4.
rem Usage: walk.bat            = gray box (Dorm_Blockout)
rem        walk.bat HQ_Slice   = high-quality slice room + character cards
set MAP=
if not "%~1"=="" set MAP=/Game/Maps/%~1
start "" "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0DormHorror.uproject" %MAP% -game -windowed -ResX=1600 -ResY=900
