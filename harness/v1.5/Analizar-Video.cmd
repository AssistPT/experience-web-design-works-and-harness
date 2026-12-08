@echo off
setlocal
if "%~1"=="" (
 echo Uso: Analizar-Video.cmd "C:\ruta\video.mp4" "C:\ruta\carpeta-nueva" "URL o procedencia" "Permiso o licencia" [opciones]
 exit /b 1
)
"%USERPROFILE%\Documents\Creative-Audiovisual-Tools\.venv\Scripts\python.exe" "%~dp0scripts\analyze-video.py" %1 --out %2 --source %3 --rights %4 %5 %6 %7 %8 %9
