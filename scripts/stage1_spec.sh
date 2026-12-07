#!/bin/sh
# Этап 1: ассемблирование тестов спецификации, режим тестирования, ошибки.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
RUN="./run.sh"
mkdir -p out

try() {
    echo "--- $*"
    "$RUN" asm "$@"
    echo "код возврата: $?"
}

echo "=== Тесты спецификации: поля (--show-fields)"
try --source examples/spec_tests.asm --output out/spec.bin --show-fields

echo "=== Ошибки параметров"
try --source no_such.asm --output out/spec.bin
try --source examples/spec_tests.asm --output no_dir/spec.bin
try --source examples --output out/spec.bin
try --source examples/spec_tests.asm --output out

echo "=== Ошибки в тексте программы"
printf 'LOAD R0, 1\nJUMP 5\n' > out/bad.asm
try --source out/bad.asm --output out/bad.bin
printf 'LOAD R8, 1\n' > out/bad.asm
try --source out/bad.asm --output out/bad.bin
printf 'LOAD R0, 33554432\n' > out/bad.asm
try --source out/bad.asm --output out/bad.bin
printf 'READ R0, 5\n' > out/bad.asm
try --source out/bad.asm --output out/bad.bin
