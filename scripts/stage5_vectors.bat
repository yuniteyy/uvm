@echo off
rem Этап 5: bitreverse() над вектором длины 10, три примера.
set "ROOT=%~dp0..\"
cd /d "%ROOT%"
if not exist out mkdir out

for %%n in (vector_1 vector_2 vector_3) do (
    echo ################ %%n
    call run.bat asm --source examples\%%n.asm --output out\%%n.bin
    call run.bat vm --program out\%%n.bin --dump out\%%n.json --range 0x1000:0x1028
    type out\%%n.json
)
