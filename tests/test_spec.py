"""Tests from the specification of the virtual machine (variant 14)."""
import unittest
from pathlib import Path

from uvm.assembler import assemble
from uvm.formatting import format_bytes, format_fields
from uvm.isa import encode, encode_program

SPEC_TESTS = (
    ("LOAD R3, 792", "A=4, B=3, C=792", "0x34, 0x8C, 0x01, 0x00"),
    ("READ R1, [678]", "A=11, B=678, C=1", "0x6B, 0x2A, 0x00, 0x40, 0x00"),
    ("WRITE [R6 + 711], R1", "A=14, B=1, C=711, D=6",
     "0x9E, 0x63, 0x81, 0x01"),
    ("BITREVERSE R5, [R0]", "A=0, B=5, C=0", "0x50, 0x00"),
)


class SpecFieldsTests(unittest.TestCase):
    """The assembler produces the fields given in the specification."""

    def test_each_command(self):
        """Every test of the specification gives identical fields."""
        for source, expected, _ in SPEC_TESTS:
            with self.subTest(source=source):
                (instruction,) = assemble(source)
                self.assertEqual(format_fields(instruction), expected)

    def test_all_commands_in_one_program(self):
        """The commands keep their order inside one program."""
        program = assemble("\n".join(src for src, _, _ in SPEC_TESTS))
        self.assertEqual(
            [format_fields(item) for item in program],
            [fields for _, fields, _ in SPEC_TESTS])


class SpecBytesTests(unittest.TestCase):
    """The machine code equals the bytes given in the specification."""

    def test_each_command(self):
        """Every test of the specification gives identical bytes."""
        for source, _, expected in SPEC_TESTS:
            with self.subTest(source=source):
                (instruction,) = assemble(source)
                self.assertEqual(
                    format_bytes(encode(instruction)), expected)

    def test_example_file(self):
        """examples/spec_tests.asm gives all the specified bytes."""
        path = Path(__file__).resolve().parent.parent / "examples"
        text = (path / "spec_tests.asm").read_text(encoding="utf-8")
        expected = ", ".join(item for _, _, item in SPEC_TESTS)
        self.assertEqual(
            format_bytes(encode_program(assemble(text))), expected)
