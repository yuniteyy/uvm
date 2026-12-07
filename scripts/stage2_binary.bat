@echo off
rem Этап 2: машинный код, размер файла, байты тестов спецификации.
set "ROOT=%~dp0..\"
cd /d "%ROOT%"
if not exist out mkdir out

echo === Ожидаются байты из спецификации и размер 15 байт
call run.bat asm --source examples\spec_tests.asm --output out\spec.bin --test
