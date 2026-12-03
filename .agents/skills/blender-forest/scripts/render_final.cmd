@echo off
rem Final render: resumes after a power cut. Removes empty placeholder frames first.
setlocal
if "%FOREST_ROOT%"=="" set "FOREST_ROOT=%USERPROFILE%\blender-forest"
cd /d "%FOREST_ROOT%"
for %%F in (render\final_2k\*.png) do if %%~zF==0 del "%%F"
if not "%BLENDER_EXE%"=="" goto run
for %%B in ("C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe") do (
    if exist %%B set "BLENDER_EXE=%%~B" & goto run
)
set "BLENDER_EXE=blender"
:run
"%BLENDER_EXE%" -b "%FOREST_ROOT%\scene\forest.blend" --python "%~dp0look.py" --python "%~dp0render_final.py" > "%FOREST_ROOT%\render\final_render.log" 2>&1
