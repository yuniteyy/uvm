#!/bin/sh
# Этап 3: интерпретатор, копирование массива, JSON-дамп памяти.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
mkdir -p out

./run.sh asm --source examples/copy_array.asm --output out/copy.bin || exit 1
echo "=== Исходный массив 0x1000..0x1020 после выполнения"
./run.sh vm --program out/copy.bin --dump out/src.json \
    --range 0x1000:0x1020 || exit 1
cat out/src.json
echo "=== Копия 0x2000..0x2020: значения должны совпасть"
./run.sh vm --program out/copy.bin --dump out/dst.json \
    --range 0x2000:0x2020 || exit 1
cat out/dst.json

echo "=== Ошибки"
./run.sh vm --program no.bin --dump out/x.json --range 0:4
echo "код возврата: $?"
./run.sh vm --program out/copy.bin --dump out/x.json --range 4:0
echo "код возврата: $?"
./run.sh vm --program out/copy.bin --dump out/x.json --range 0:4 \
    --memory-size 16
echo "код возврата: $?"
