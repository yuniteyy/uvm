#!/bin/sh
# Этап 5: bitreverse() над вектором длины 10, три примера программ.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
mkdir -p out

for name in vector_1 vector_2 vector_3; do
    echo "################ $name"
    ./run.sh asm --source "examples/$name.asm" --output "out/$name.bin" \
        || exit 1
    ./run.sh vm --program "out/$name.bin" --dump "out/$name.json" \
        --range 0x1000:0x1028 || exit 1
    cat "out/$name.json"
done
