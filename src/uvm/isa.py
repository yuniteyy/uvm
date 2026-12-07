"""Instruction formats of the educational virtual machine (UVM).

Every instruction is described by its size in bytes and by the bit
fields it consists of. Field ``A`` is always the operation code.
"""
from dataclasses import dataclass, field

from uvm.errors import FieldError

REGISTER_COUNT = 8
OPCODE_NAME = "A"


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


OPCODE_FIELD = Field(OPCODE_NAME, 0, 4)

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
