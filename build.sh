#!/bin/bash
echo "============================================"
echo "  L2 Quest Adder — Build .exe (Linux/Mac)"
echo "============================================"

# Зависимости
echo "[1/4] Installing dependencies..."
pip install -r requirements.txt --quiet

# Иконка
echo "[2/4] Creating icon..."
python src/assets/create_icon.py

# Очистка
echo "[3/4] Cleaning old builds..."
rm -rf dist build L2QuestAdder.spec

# Сборка
echo "[4/4] Building..."
pyinstaller \
    --name "L2QuestAdder" \
    --icon "src/assets/icon.ico" \
    --onefile \
    --windowed \
    --add-data "src/assets/icon.ico:assets" \
    --paths "src" \
    src/main.py

echo ""
echo "Done! dist/L2QuestAdder"


