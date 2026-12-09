@echo off
rem Double-click this file to make the ElevenLabs audio for the Affirmations app.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 make_voice.py %*
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python is not installed. Get it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
  ) else (
    python make_voice.py %*
  )
)
echo.
pause
