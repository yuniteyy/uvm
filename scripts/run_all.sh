#!/bin/sh
# Запуск всех проверочных скриптов подряд.
DIR="$(cd "$(dirname "$0")" && pwd)"
for script in stage1_spec stage2_binary; do
    echo "################ $script"
    "$DIR/$script.sh" || exit 1
done
