@echo off
rem Этап 1: ассемблирование тестов спецификации, режим тестирования.
set "ROOT=%~dp0..\"
cd /d "%ROOT%"
if not exist out mkdir out

echo === Тесты спецификации: ожидаются поля из задания
call run.bat asm --source examples\spec_tests.asm --output out\spec.bin --show-fields

echo === Ошибки параметров
call run.bat asm --source no_such.asm --output out\spec.bin
call run.bat asm --source examples\spec_tests.asm --output no_dir\spec.bin

echo === Ошибки в тексте программы
echo LOAD R8, 1> out\bad.asm
call run.bat asm --source out\bad.asm --output out\bad.bin
