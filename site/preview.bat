@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo   Предпросмотр сайта EQLBM.CLUB
echo   -----------------------------
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo   Python не найден.
  echo   Скачай тут: https://www.python.org/downloads/
  echo   При установке поставь галочку "Add Python to PATH".
  echo.
  pause
  exit /b
)

python -m pip install --quiet --disable-pip-version-check pyyaml jinja2

echo   Собираю...
python build.py
if errorlevel 1 (
  echo.
  echo   Сборка не прошла. Текст ошибки выше.
  echo.
  pause
  exit /b
)

echo.
echo   Открываю сайт в браузере.
echo.
echo   Чтобы закрыть предпросмотр — просто закрой это окно.
echo.

cd dist
start "" http://localhost:8000/
python -m http.server 8000
