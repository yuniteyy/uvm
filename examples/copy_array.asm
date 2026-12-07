; Копирование массива из 8 слов с адреса 0x1000 на адрес 0x2000.
; Сначала исходный массив заполняется константами, затем копируется.
LOAD R7, 0x1000        ; R7 - база исходного массива
LOAD R6, 0x2000        ; R6 - база массива-приёмника

; Заполнение исходного массива
LOAD R1, 11
WRITE [R7 + 0], R1
LOAD R1, 22
WRITE [R7 + 4], R1
LOAD R1, 33
WRITE [R7 + 8], R1
LOAD R1, 44
WRITE [R7 + 12], R1
LOAD R1, 55
WRITE [R7 + 16], R1
LOAD R1, 66
WRITE [R7 + 20], R1
LOAD R1, 77
WRITE [R7 + 24], R1
LOAD R1, 88
WRITE [R7 + 28], R1

; Копирование: READ с абсолютным адресом, WRITE по базе R6
READ R2, [4096]
WRITE [R6 + 0], R2
READ R2, [4100]
WRITE [R6 + 4], R2
READ R2, [4104]
WRITE [R6 + 8], R2
READ R2, [4108]
WRITE [R6 + 12], R2
READ R2, [4112]
WRITE [R6 + 16], R2
READ R2, [4116]
WRITE [R6 + 20], R2
READ R2, [4120]
WRITE [R6 + 24], R2
READ R2, [4124]
WRITE [R6 + 28], R2
