@echo off
rem Этап 4: команда bitreverse(), результаты вычислений в памяти.
set "ROOT=%~dp0..\"
cd /d "%ROOT%"
if not exist out mkdir out

call run.bat asm --source examples\bitreverse.asm --output out\br.bin
echo === Результаты bitreverse (0x2000..0x2018)
call run.bat vm --program out\br.bin --dump out\br_dst.json --range 0x2000:0x2018
type out\br_dst.json
