"""Tests of the encoding and decoding of instructions."""
import unittest

from uvm.assembler import assemble
from uvm.errors import DecodeError, FieldError
from uvm.isa import (
    BITREVERSE, LOAD, READ, WRITE, Instruction, decode, encode,
    encode_program)


class EncodeTests(unittest.TestCase):
    """Instructions are translated into little-endian bytes."""

    def test_sizes(self):
        """Every instruction has the size from the specification."""
        sizes = {LOAD: 4, READ: 5, WRITE: 4, BITREVERSE: 2}
        operands = {"B": 1, "C": 1, "D": 1}
        for spec, size in sizes.items():
            with self.subTest(spec=spec.mnemonic):
                data = encode(Instruction(spec, operands))
                self.assertEqual(len(data), size)

    def test_maximal_fields(self):
        """The largest operands fill all the bits of the fields."""
        data = encode(Instruction(LOAD, {"B": 7, "C": (1 << 25) - 1}))
        self.assertEqual(data, bytes.fromhex("F4FFFFFF"))

    def test_field_overflow(self):
        """An operand wider than its field is not encoded."""
        with self.assertRaises(FieldError):
            encode(Instruction(LOAD, {"B": 8, "C": 0}))


class DecodeTests(unittest.TestCase):
    """Machine code is translated back into instructions."""

    def test_round_trip(self):
        """Decoding of encoded program restores the instructions."""
        program = assemble(
            "LOAD R7, 33554431\nREAD R2, [67108863]\n"
            "WRITE [R5 + 32767], R6\nBITREVERSE R1, [R4]")
        data = encode_program(program)
        offset, restored = 0, []
        while offset < len(data):
            instruction = decode(data, offset)
            restored.append(instruction)
            offset += instruction.spec.size
        self.assertEqual(restored, program)

    def test_unknown_opcode(self):
        """Operation codes absent in the specification are rejected."""
        with self.assertRaises(DecodeError):
            decode(bytes([0x0F, 0, 0, 0]))

    def test_truncated(self):
        """A cut instruction is rejected."""
        with self.assertRaises(DecodeError):
            decode(bytes([0x34, 0x8C]))

    def test_limit(self):
        """The readable area can be smaller than the data."""
        with self.assertRaises(DecodeError):
            decode(bytes.fromhex("348C0100"), 0, 3)

    def test_end_of_program(self):
        """Reading at the end of the area is an error."""
        with self.assertRaises(DecodeError):
            decode(b"", 0)
