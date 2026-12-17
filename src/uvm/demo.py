"""Convenient stage demonstrations and interactive UVM exercises."""
from itertools import takewhile
import json
from pathlib import Path
import subprocess
import sys

from uvm import asm_cli, vm_cli
from uvm.__main__ import main as original_main
from uvm.alu import WORD_BITS
from uvm.assembler import assemble
from uvm.errors import UvmError
from uvm.formatting import format_fields
from uvm.isa import LOAD, encode_program
from uvm.machine import Machine, WORD_BYTES

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "examples"
OUT = ROOT / "out"
BASE = 0x1000
DEST = 0x2000
VECTOR_LENGTH = 10
COPY_LENGTH = 8
ALU_LENGTH = 6
LOAD_LIMIT = next(field.limit for field in LOAD.fields if field.name == "C")


def show_fields():
    """Stage 1: parse the original file and print the real fields."""
    print("\nЭтап 1. Разбор текста ассемблера")
    source = (EXAMPLES / "spec_tests.asm").read_text(encoding="utf-8")
    print(source.rstrip())
    print("\nПромежуточное представление:")
    for instruction in assemble(source):
        print(f"{instruction.spec.mnemonic}: {format_fields(instruction)}")
    return 0


def assemble_file(source, name, test=False):
    """Run the original assembler and return its binary path or None."""
    OUT.mkdir(exist_ok=True)
    binary = OUT / f"{name}.bin"
    args = ["--source", str(source), "--output", str(binary)]
    if test:
        args.append("--test")
    if asm_cli.main(args):
        return None
    print(f"Машинный код: {binary}")
    return binary


def show_binary():
    """Stage 2: generate actual machine code for the specification."""
    print("\nЭтап 2. Машинный код команд из спецификации")
    binary = assemble_file(EXAMPLES / "spec_tests.asm", "spec", True)
    return int(binary is None)


def execute_dump(binary, name, start, end):
    """Run the real VM and load its newly created JSON memory dump."""
    path = OUT / f"{name}.json"
    args = ["--program", str(binary), "--dump", str(path),
            "--range", f"{start}:{end}"]
    if vm_cli.main(args):
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def dump_words(dump):
    """Return the values in a JSON memory dump."""
    return [cell["value"] for cell in dump["memory"]]


def dump_vector(binary, name, base, count):
    """Dump exactly ``count`` words from the given base address."""
    return execute_dump(binary, name, base, base + count * WORD_BYTES)


def show_table(before, after):
    """Show actual input and output values, in decimal and hex."""
    print("\n № | Исходное число | Результат (dec) | Результат (hex)")
    print("---+----------------+----------------+----------------")
    for number, (old, new) in enumerate(zip(before, after), 1):
        print(f"{number:2} | {old:14} | {new:14} | 0x{new:08X}")


def show_copy():
    """Stage 3: run copying program and compare two real memory dumps."""
    print("\nЭтап 3. Копирование массива из 0x1000 в 0x2000")
    binary = assemble_file(EXAMPLES / "copy_array.asm", "copy")
    if binary is None:
        return 1
    source = dump_vector(binary, "copy_source", BASE, COPY_LENGTH)
    target = dump_vector(binary, "copy_target", DEST, COPY_LENGTH)
    if source is None or target is None:
        return 1
    before, after = dump_words(source), dump_words(target)
    show_table(before, after)
    equal = before == after
    print("Массивы совпадают: " + ("да" if equal else "нет"))
    return int(not equal)


def show_alu():
    """Stage 4: execute BITREVERSE on six values using the real VM."""
    print("\nЭтап 4. BITREVERSE — обращение порядка 32 бит")
    binary = assemble_file(EXAMPLES / "bitreverse.asm", "bitreverse")
    if binary is None:
        return 1
    source = dump_vector(binary, "bitreverse_source", BASE, ALU_LENGTH)
    target = dump_vector(binary, "bitreverse", DEST, ALU_LENGTH)
    if source is None or target is None:
        return 1
    before, after = dump_words(source), dump_words(target)
    show_table(before, after)
    print(f"Биты первого числа: {before[0]:0{WORD_BITS}b}")
    print(f"После BITREVERSE:   {after[0]:0{WORD_BITS}b}")
    return 0


def initial_values(source, count):
    """Use the real VM to obtain the vector before its first reversal."""
    program = assemble(source)
    prefix = list(takewhile(
        lambda instr: instr.spec.mnemonic != "BITREVERSE", program))
    machine = Machine(encode_program(prefix))
    machine.run()
    return [machine.read_word(BASE + index * WORD_BYTES)
            for index in range(count)]


def run_vector(source, name, count=VECTOR_LENGTH):
    """Assemble, execute and show a vector's actual before/after values."""
    print(f"\n--- {source.name}: вектор из {count} элементов ---")
    before = initial_values(source.read_text(encoding="utf-8"), count)
    binary = assemble_file(source, name)
    if binary is None:
        return 1
    dump = dump_vector(binary, name, BASE, count)
    if dump is None:
        return 1
    print(f"Вектор изменён по исходным адресам с 0x{BASE:X}:")
    show_table(before, dump_words(dump))
    return 0


def vector_example(number):
    """Run a single original example of the final task."""
    name = f"vector_{number}"
    return run_vector(EXAMPLES / f"{name}.asm", name)


def show_vectors():
    """Stage 5: demonstrate three different ten-element vectors."""
    print("\nЭтап 5. BITREVERSE над тремя векторами длины 10")
    results = [vector_example(number) for number in (1, 2, 3)]
    return int(any(results))


def parse_values(text):
    """Parse one to ten unsigned constants representable by LOAD."""
    values = [int(token, 0) for token in text.replace(",", " ").split()]
    if not 1 <= len(values) <= VECTOR_LENGTH:
        raise ValueError(f"введи от 1 до {VECTOR_LENGTH} чисел")
    if any(not 0 <= value < LOAD_LIMIT for value in values):
        raise ValueError(f"числа должны быть от 0 до {LOAD_LIMIT - 1}")
    return values


def make_vector_source(values):
    """Generate ordinary UVM instructions for in-place bit reversal."""
    lines = [f"LOAD R7, {BASE:#x}"]
    for index, value in enumerate(values):
        lines.extend((f"LOAD R1, {value}",
                      f"WRITE [R7 + {index * WORD_BYTES}], R1"))
    for index in range(len(values)):
        addr = BASE + index * WORD_BYTES
        lines.extend((f"LOAD R1, {addr}", "BITREVERSE R2, [R1]",
                      "WRITE [R1], R2"))
    return "\n".join(lines) + "\n"


def custom_vector():
    """Allow changing the input data without editing the examples."""
    print(f"Введи 1–{VECTOR_LENGTH} чисел через пробел или запятую.")
    print(f"Допустимо 0..{LOAD_LIMIT - 1} (поле LOAD — 25 бит).")
    print("Например: 1 2 3 4 5 6 7 8 9 10 или 0xF, 0b101, 100")
    text = input("Числа: ").strip()
    if not text:
        return 0
    values = parse_values(text)
    OUT.mkdir(exist_ok=True)
    path = OUT / "custom.asm"
    source = make_vector_source(values)
    path.write_text(source, encoding="utf-8")
    print("\nСгенерированные команды:")
    print(source, end="")
    return run_vector(path, "custom", len(values))


def read_program():
    """Accept one assembly instruction on each line until a blank line."""
    lines = []
    print("Вводи команды LOAD, READ, WRITE, BITREVERSE по одной строке.")
    print("Пустая строка завершает ввод. Пример: LOAD R1, 15")
    print("Затем две отдельные строки: LOAD R7, 0x1000 и WRITE [R7], R1")
    while True:
        line = input("asm> ")
        if not line.strip():
            return "\n".join(lines)
        lines.append(line)


def custom_code():
    """Assemble and execute an arbitrary short source and display its dump."""
    source = read_program()
    if not source:
        return 0
    span = input("Диапазон дампа [0x1000:0x1004]: ").strip()
    span = span or "0x1000:0x1004"
    OUT.mkdir(exist_ok=True)
    path = OUT / "custom_code.asm"
    path.write_text(source, encoding="utf-8")
    binary = assemble_file(path, "custom_code", test=True)
    if binary is None:
        return 1
    target = OUT / "custom_code.json"
    args = ["--program", str(binary), "--dump", str(target), "--range", span]
    status = vm_cli.main(args)
    if not status:
        data = json.loads(target.read_text(encoding="utf-8"))
        print("Первые 32 слова дампа:")
        print(json.dumps(data["memory"][:32], indent=2))
    return status


def show_errors():
    """Demonstrate actual assembler validation failures."""
    print("\nОбработка ошибок (сообщения об ошибках ожидаются)")
    failed = False
    for source in ("JUMP R1", "LOAD R8, 1", f"LOAD R1, {LOAD_LIMIT}"):
        print(f"Вход: {source}")
        try:
            assemble(source)
        except UvmError as error:
            print(f"Ошибка: {error}")
        else:
            print("Некорректная команда не выявлена!")
            failed = True
    return int(failed)


def run_tests(extra=()):
    """Run the project's actual unittest suite."""
    print("\nАвтоматические тесты", flush=True)
    command = [sys.executable, "-m", "unittest", "discover", "-s",
               str(ROOT / "tests"), "-v", *extra]
    return subprocess.run(command, cwd=ROOT, check=False).returncode


def safe_call(action, *args):
    """Keep the menu open after errors or cancelled user input."""
    try:
        return action(*args)
    except (OSError, ValueError, UvmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    except SystemExit as error:
        return error.code
    except (EOFError, KeyboardInterrupt):
        print("\nДействие отменено.")
        return 1


def show_all():
    """Run all five stages, error checks and unit tests without input."""
    actions = (show_fields, show_binary, show_copy, show_alu, show_vectors,
               show_errors, run_tests)
    results = [safe_call(action) for action in actions]
    status = int(any(results))
    print("\nИтог: " + ("есть ошибки" if status else "все проверки прошли"))
    return status


MENU = """
=== UVM | Вариант 14 ===
1. Этап 1 — поля инструкций
2. Этап 2 — машинный код
3. Этап 3 — копирование массива и дамп памяти
4. Этап 4 — BITREVERSE и результаты
5. Этап 5 — три вектора по 10 элементов
6. Автоматические тесты
7. Ввести свои числа для BITREVERSE
8. Ввести свою программу на ассемблере
9. Запустить все этапы и тесты
10. Показать обработку ошибок
0. Выход
"""

ACTIONS = {
    "1": show_fields, "fields": show_fields,
    "2": show_binary, "binary": show_binary,
    "3": show_copy, "copy": show_copy,
    "4": show_alu, "alu": show_alu,
    "5": show_vectors, "vectors": show_vectors,
    "6": run_tests, "test": run_tests, "tests": run_tests,
    "7": custom_vector, "custom": custom_vector,
    "8": custom_code, "code": custom_code,
    "9": show_all, "all": show_all,
    "10": show_errors, "errors": show_errors,
}


def menu():
    """Dispatch a selected stage and return after Enter."""
    while True:
        print(MENU)
        try:
            choice = input("Выбери номер: ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        if choice == "0":
            return 0
        action = ACTIONS.get(choice)
        if action is None:
            print("Выбери число от 0 до 10.")
            continue
        status = safe_call(action)
        if status:
            print(f"Код завершения: {status}")
        try:
            input("\nEnter — вернуться в меню...")
        except (EOFError, KeyboardInterrupt):
            return 0


def main(argv=None):
    """Support both defense shortcuts and the original asm/vm CLI."""
    args = sys.argv[1:] if argv is None else argv
    if not args:
        return menu()
    if args[0].lower() in ("test", "tests"):
        return safe_call(run_tests, args[1:])
    if len(args) == 1:
        name = args[0].lower()
        if name in ACTIONS:
            return safe_call(ACTIONS[name])
        if name in ("vector1", "vector2", "vector3"):
            return safe_call(vector_example, int(name[-1]))
        if name in ("help", "--help"):
            print(MENU)
            print("run test | run all | run custom | run vector1")
            print("run asm --help | run vm --help — исходная CLI")
            return 0
    return original_main(args)


if __name__ == "__main__":
    sys.exit(main())
