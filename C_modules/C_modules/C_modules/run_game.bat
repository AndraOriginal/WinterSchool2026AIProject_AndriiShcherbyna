@echo off
REM Переходимо в теку, де лежить цей .bat і main.py
cd /d "%~dp0"

REM Запускаємо гру
python main.py

REM Щоб вікно консолі не закривалося одразу
pause
