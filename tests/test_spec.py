"""Tests from the specification of the virtual machine (variant 14)."""
import unittest

from uvm.assembler import assemble
from uvm.formatting import format_fields

SPEC_TESTS = (
    ("LOAD R3, 792", "A=4, B=3, C=792"),
    ("READ R1, [678]", "A=11, B=678, C=1"),
    ("WRITE [R6 + 711], R1", "A=14, B=1, C=711, D=6"),
    ("BITREVERSE R5, [R0]", "A=0, B=5, C=0"),
)


class SpecFieldsTests(unittest.TestCase):
    """The assembler produces the fields given in the specification."""

    def test_each_command(self):
        """Every test of the specification gives identical fields."""
        for source, expected in SPEC_TESTS:
            with self.subTest(source=source):
                (instruction,) = assemble(source)
                self.assertEqual(format_fields(instruction), expected)

    def test_all_commands_in_one_program(self):
        """The commands keep their order inside one program."""
        program = assemble("\n".join(src for src, _ in SPEC_TESTS))
        self.assertEqual(
            [format_fields(item) for item in program],
            [fields for _, fields in SPEC_TESTS])
