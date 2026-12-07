@echo off
rem Этап 3: интерпретатор, копирование массива, JSON-дамп памяти.
set "ROOT=%~dp0..\"
cd /d "%ROOT%"
if not exist out mkdir out

call run.bat asm --source examples\copy_array.asm --output out\copy.bin
echo === Исходный массив
call run.bat vm --program out\copy.bin --dump out\src.json --range 0x1000:0x1020
type out\src.json
echo === Копия: значения должны совпасть
call run.bat vm --program out\copy.bin --dump out\dst.json --range 0x2000:0x2020
type out\dst.json
