@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo   Сборка сайта EQLBM.CLUB
echo   ------------------------
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo   Python не найден.
  echo.
  echo   Скачай его тут: https://www.python.org/downloads/
  echo   При установке обязательно поставь галочку "Add Python to PATH".
  echo   Потом запусти этот файл заново.
  echo.
  pause
  exit /b
)

python -m pip install --quiet --disable-pip-version-check pyyaml jinja2
if errorlevel 1 (
  echo   Не удалось поставить библиотеки. Проверь интернет.
  echo.
  pause
  exit /b
)

python build.py
if errorlevel 1 (
  echo.
  echo   Сборка не прошла. Текст ошибки выше — пришли его мне.
  echo.
  pause
  exit /b
)

echo.
echo   Готово. Страницы лежат в папке dist
echo.
echo   Чтобы посмотреть сайт — запусти preview.bat
echo.
pause
