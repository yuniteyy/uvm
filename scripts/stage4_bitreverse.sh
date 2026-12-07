#!/bin/sh
# Этап 4: команда bitreverse(), результаты вычислений в памяти.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
mkdir -p out

./run.sh asm --source examples/bitreverse.asm --output out/br.bin || exit 1
echo "=== Исходные значения 0x1000..0x1018 (1, 15, 0x12345, 0x1FFFFFF, 0, 0xAAAAAA)"
./run.sh vm --program out/br.bin --dump out/br_src.json \
    --range 0x1000:0x1018 || exit 1
cat out/br_src.json
echo "=== Результаты bitreverse 0x2000..0x2018"
echo "=== Ожидается: 0x80000000, 0xF0000000, 0xA2C48000, 0xFFFFFF80, 0, 0x55555500"
./run.sh vm --program out/br.bin --dump out/br_dst.json \
    --range 0x2000:0x2018 || exit 1
cat out/br_dst.json
