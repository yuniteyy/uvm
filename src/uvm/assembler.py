"""Translation of the assembler text into the intermediate form.

Syntax of one line (``;`` or ``#`` starts a comment)::

    LOAD R3, 792            ; R3 = 792
    READ R1, [678]          ; R1 = memory[678]
    WRITE [R6 + 711], R1    ; memory[R6 + 711] = R1
    BITREVERSE R5, [R0]     ; R5 = bitreverse(memory[R0])
"""
import re
from dataclasses import dataclass

from uvm.errors import AsmError, FieldError
from uvm.isa import BY_MNEMONIC, REGISTER_COUNT, Instruction, check_operands

COMMENT = re.compile(r"[;#]")
LINE = re.compile(r"(\S+)\s*(.*)")
REGISTER = re.compile(r"[rR]([0-9]+)")
OPERAND_SEPARATOR = ","
OFFSET_SEPARATOR = "+"
OPEN_BRACKET = "["
CLOSE_BRACKET = "]"

KIND_REG = "reg"
KIND_NUM = "num"
KIND_ABS = "abs"
KIND_PTR = "ptr"
KIND_BASE = "base"


@dataclass(frozen=True)
class Operand:
    """Syntax of an operand and the fields it fills."""

    kind: str
    fields: tuple


SYNTAX = {
    "LOAD": (Operand(KIND_REG, ("B",)), Operand(KIND_NUM, ("C",))),
    "READ": (Operand(KIND_REG, ("C",)), Operand(KIND_ABS, ("B",))),
    "WRITE": (Operand(KIND_BASE, ("D", "C")), Operand(KIND_REG, ("B",))),
    "BITREVERSE": (Operand(KIND_REG, ("B",)), Operand(KIND_PTR, ("C",))),
}


def parse_register(text, line):
    """Return the number of the register written as ``R3``."""
    match = REGISTER.fullmatch(text)
    if not match:
        raise AsmError(line, f"ожидался регистр, получено '{text}'")
    number = int(match.group(1))
    if number >= REGISTER_COUNT:
        raise AsmError(
            line, f"нет регистра '{text}', допустимы R0..R"
            f"{REGISTER_COUNT - 1}")
    return number


def parse_number(text, line):
    """Return a decimal, ``0x`` hexadecimal or ``0b`` binary number."""
    try:
        return int(text, 0)
    except ValueError:
        raise AsmError(
            line, f"ожидалось число, получено '{text}'") from None


def unwrap(text, line):
    """Return the text inside square brackets without spaces."""
    if not (text.startswith(OPEN_BRACKET)
            and text.endswith(CLOSE_BRACKET)):
        raise AsmError(line, f"ожидалось выражение в [], получено '{text}'")
    return "".join(text[1:-1].split())


def parse_abs(text, line):
    """Parse ``[address]``; return the address."""
    return (parse_number(unwrap(text, line), line),)


def parse_ptr(text, line):
    """Parse ``[Rn]``; return the register number."""
    return (parse_register(unwrap(text, line), line),)


def parse_base(text, line):
    """Parse ``[Rn]`` or ``[Rn + offset]``; return register and offset."""
    base, plus, offset = unwrap(text, line).partition(OFFSET_SEPARATOR)
    number = parse_number(offset, line) if plus else 0
    return parse_register(base, line), number


PARSERS = {
    KIND_REG: lambda text, line: (parse_register(text, line),),
    KIND_NUM: lambda text, line: (parse_number(text, line),),
    KIND_ABS: parse_abs,
    KIND_PTR: parse_ptr,
    KIND_BASE: parse_base,
}


def split_operands(text):
    """Split the operand part of a line by commas."""
    if not text.strip():
        return []
    return [part.strip() for part in text.split(OPERAND_SEPARATOR)]


def assemble_line(number, text):
    """Translate one source line; return ``None`` for an empty line."""
    body = COMMENT.split(text, maxsplit=1)[0].strip()
    if not body:
        return None
    name, rest = LINE.fullmatch(body).groups()
    mnemonic = name.upper()
    if mnemonic not in BY_MNEMONIC:
        raise AsmError(number, f"неизвестная команда '{name}'")
    syntax = SYNTAX[mnemonic]
    parts = split_operands(rest)
    if len(parts) != len(syntax):
        raise AsmError(
            number, f"{mnemonic} требует операндов: {len(syntax)}, "
            f"получено: {len(parts)}")
    operands = {}
    for operand, part in zip(syntax, parts):
        values = PARSERS[operand.kind](part, number)
        operands.update(zip(operand.fields, values))
    spec = BY_MNEMONIC[mnemonic]
    try:
        check_operands(spec, operands)
    except FieldError as error:
        raise AsmError(number, str(error)) from None
    return Instruction(spec, operands)


def assemble(source):
    """Translate the assembler text into a list of instructions."""
    program = []
    for number, text in enumerate(source.splitlines(), start=1):
        instruction = assemble_line(number, text)
        if instruction is not None:
            program.append(instruction)
    return program
