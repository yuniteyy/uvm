"""Instruction formats of the educational virtual machine (UVM).

Every instruction is described by its size in bytes and by the bit
fields it consists of. Field ``A`` is always the operation code.
"""
from dataclasses import dataclass, field

from uvm.errors import DecodeError, FieldError

REGISTER_COUNT = 8
OPCODE_NAME = "A"
OPCODE_BITS = 4
OPCODE_MASK = (1 << OPCODE_BITS) - 1
BYTE_ORDER = "little"


@dataclass(frozen=True)
class Field:
    """A bit field: ``width`` bits starting from the bit ``start``."""

    name: str
    start: int
    width: int

    @property
    def limit(self):
        """Return the first value that does not fit into the field."""
        return 1 << self.width


@dataclass(frozen=True)
class Spec:
    """Format of one instruction."""

    mnemonic: str
    opcode: int
    size: int
    fields: tuple


@dataclass(frozen=True)
class Instruction:
    """Intermediate representation of one instruction."""

    spec: Spec
    operands: dict = field(default_factory=dict)

    def fields(self):
        """Return the list of ``(name, value)`` pairs, ``A`` first."""
        pairs = [(OPCODE_NAME, self.spec.opcode)]
        for item in self.spec.fields:
            pairs.append((item.name, self.operands[item.name]))
        return pairs


LOAD = Spec("LOAD", 4, 4, (
    Field("B", 4, 3), Field("C", 7, 25)))
READ = Spec("READ", 11, 5, (
    Field("B", 4, 26), Field("C", 30, 3)))
WRITE = Spec("WRITE", 14, 4, (
    Field("B", 4, 3), Field("C", 7, 15), Field("D", 22, 3)))
BITREVERSE = Spec("BITREVERSE", 0, 2, (
    Field("B", 4, 3), Field("C", 7, 3)))

SPECS = (LOAD, READ, WRITE, BITREVERSE)
BY_MNEMONIC = {spec.mnemonic: spec for spec in SPECS}
BY_OPCODE = {spec.opcode: spec for spec in SPECS}


def check_operands(spec, operands):
    """Check that every operand fits into its field.

    Raises ``FieldError`` for the first operand that does not fit.
    """
    for item in spec.fields:
        value = operands[item.name]
        if not 0 <= value < item.limit:
            raise FieldError(
                f"поле {item.name} команды {spec.mnemonic}: значение "
                f"{value} вне диапазона 0..{item.limit - 1}")


def encode(instruction):
    """Translate an instruction into its machine code (little-endian)."""
    spec = instruction.spec
    check_operands(spec, instruction.operands)
    code = spec.opcode
    for item in spec.fields:
        code |= instruction.operands[item.name] << item.start
    return code.to_bytes(spec.size, BYTE_ORDER)


def encode_program(program):
    """Translate a list of instructions into one block of bytes."""
    return b"".join(encode(instruction) for instruction in program)


def decode(data, offset=0, end=None):
    """Read the instruction located at ``offset`` of ``data``.

    ``end`` limits the readable area; it defaults to the end of ``data``.
    Raises ``DecodeError`` for an unknown operation code or when the
    instruction does not fit into the readable area.
    """
    end = len(data) if end is None else end
    if offset >= end:
        raise DecodeError(f"адрес {offset}: конец программы")
    opcode = data[offset] & OPCODE_MASK
    spec = BY_OPCODE.get(opcode)
    if spec is None:
        raise DecodeError(f"адрес {offset}: неизвестный код операции {opcode}")
    if offset + spec.size > end:
        raise DecodeError(
            f"адрес {offset}: команда {spec.mnemonic} обрезана, нужно "
            f"{spec.size} байт")
    code = int.from_bytes(data[offset:offset + spec.size], BYTE_ORDER)
    operands = {
        item.name: (code >> item.start) & (item.limit - 1)
        for item in spec.fields}
    return Instruction(spec, operands)
