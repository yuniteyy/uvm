; Вектор 2: степени двойки 2^0 .. 2^9.
; Поэлементно bitreverse над вектором из 10 слов по адресу 0x1000.
; Результат записывается в исходный вектор.
LOAD R7, 0x1000        ; R7 - база вектора

; Заполнение вектора
LOAD R1, 1
WRITE [R7 + 0], R1
LOAD R1, 2
WRITE [R7 + 4], R1
LOAD R1, 4
WRITE [R7 + 8], R1
LOAD R1, 8
WRITE [R7 + 12], R1
LOAD R1, 16
WRITE [R7 + 16], R1
LOAD R1, 32
WRITE [R7 + 20], R1
LOAD R1, 64
WRITE [R7 + 24], R1
LOAD R1, 128
WRITE [R7 + 28], R1
LOAD R1, 256
WRITE [R7 + 32], R1
LOAD R1, 512
WRITE [R7 + 36], R1

; Для каждого элемента: R1 = адрес, R2 = bitreverse, запись обратно
LOAD R1, 4096
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4100
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4104
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4108
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4112
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4116
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4120
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4124
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4128
BITREVERSE R2, [R1]
WRITE [R1], R2
LOAD R1, 4132
BITREVERSE R2, [R1]
WRITE [R1], R2
