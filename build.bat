@echo off
chcp 65001 > nul
echo ============================================
echo   L2 Quest Adder — Сборка .exe
echo ============================================
echo.

:: Проверяем Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python не найден! Установи Python 3.10+
    pause
    exit /b 1
)

:: Устанавливаем зависимости
echo [1/4] Установка зависимостей...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Не удалось установить зависимости!
    pause
    exit /b 1
)

:: Генерируем иконку
echo [2/4] Создание иконки...
python src/assets/create_icon.py

:: Очищаем старые артефакты
echo [3/4] Очистка старых файлов...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist L2QuestAdder.spec del L2QuestAdder.spec

:: Собираем .exe
echo [4/4] Сборка приложения...
pyinstaller ^
    --name "L2QuestAdder" ^
    --icon "src/assets/icon.ico" ^
    --onefile ^
    --windowed ^
    --add-data "src/assets/icon.ico;assets" ^
    --paths "src" ^
    src/main.py

if errorlevel 1 (
    echo.
    echo [ERROR] Сборка завершилась с ошибкой!
    pause
    exit /b 1
)

echo.
echo ============================================
echo   ГОТОВО!
echo   Файл: dist\L2QuestAdder.exe
echo ============================================
pause


