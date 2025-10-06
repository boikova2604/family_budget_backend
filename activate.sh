#!/bin/bash
# Скрипт для активации виртуального окружения

echo "Активация виртуального окружения..."

# Добавляем uv в PATH
export PATH="$HOME/.local/bin:$PATH"

# Активируем виртуальное окружение
source .venv/bin/activate

echo "Виртуальное окружение активировано!"
echo "Python версия: $(python --version)"
echo "Python путь: $(which python)"
echo ""
echo "Для деактивации выполните: deactivate"
