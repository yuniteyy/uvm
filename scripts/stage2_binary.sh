#!/bin/sh
# Этап 2: машинный код, размер файла, байты тестов спецификации.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
mkdir -p out

echo "=== Ожидаются байты из спецификации и размер 15 байт"
./run.sh asm --source examples/spec_tests.asm --output out/spec.bin --test
echo "код возврата: $?"
echo "=== Содержимое файла (hex)"
od -An -tx1 out/spec.bin
echo "=== Внутреннее представление (--show-fields)"
./run.sh asm --source examples/spec_tests.asm --output out/spec.bin \
    --show-fields
