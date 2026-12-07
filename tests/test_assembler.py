"""Tests of the assembler language parser."""
import unittest

from uvm.assembler import assemble
from uvm.errors import AsmError
from uvm.isa import BITREVERSE, LOAD, READ, WRITE


class SyntaxTests(unittest.TestCase):
    """Valid assembler text is translated into instructions."""

    def test_empty_program(self):
        """Comments and blank lines produce no instructions."""
        self.assertEqual(assemble("\n  \n; text\n# text\n"), [])

    def test_case_and_spaces(self):
        """Mnemonics and registers are case-insensitive."""
        (instruction,) = assemble("  load   r2 ,  5  ; comment")
        self.assertEqual(instruction.spec, LOAD)
        self.assertEqual(instruction.operands, {"B": 2, "C": 5})

    def test_number_bases(self):
        """Decimal, hexadecimal and binary numbers are accepted."""
        program = assemble("LOAD R0, 0x10\nLOAD R0, 0b101\nLOAD R0, 7")
        self.assertEqual([item.operands["C"] for item in program],
                         [16, 5, 7])

    def test_tab_separator(self):
        """A tab may separate the mnemonic from the operands."""
        (instruction,) = assemble("LOAD\tR1, 2")
        self.assertEqual(instruction.operands, {"B": 1, "C": 2})

    def test_read(self):
        """READ takes a register and an absolute address."""
        (instruction,) = assemble("READ R4, [0x20]")
        self.assertEqual(instruction.spec, READ)
        self.assertEqual(instruction.operands, {"B": 32, "C": 4})

    def test_write_with_and_without_offset(self):
        """The offset of WRITE is optional."""
        short, full = assemble("WRITE [R2], R1\nWRITE [R2+8], R1")
        self.assertEqual(short.spec, WRITE)
        self.assertEqual(short.operands, {"B": 1, "C": 0, "D": 2})
        self.assertEqual(full.operands, {"B": 1, "C": 8, "D": 2})

    def test_bitreverse(self):
        """BITREVERSE takes a register and a pointer register."""
        (instruction,) = assemble("BITREVERSE R7, [R3]")
        self.assertEqual(instruction.spec, BITREVERSE)
        self.assertEqual(instruction.operands, {"B": 7, "C": 3})


class ErrorTests(unittest.TestCase):
    """Invalid assembler text is reported with the line number."""

    def assert_error(self, source, line, text):
        """Check the line number and a part of the message."""
        with self.assertRaises(AsmError) as context:
            assemble(source)
        self.assertEqual(context.exception.line, line)
        self.assertIn(text, str(context.exception))

    def test_unknown_command(self):
        """An unknown mnemonic is rejected."""
        self.assert_error("LOAD R0, 1\nJUMP 3", 2, "неизвестная команда")

    def test_operand_count(self):
        """The number of operands is checked."""
        self.assert_error("LOAD R0", 1, "требует операндов")
        self.assert_error("BITREVERSE R0, [R1], 3", 1, "требует операндов")

    def test_bad_register(self):
        """Registers are R0..R7."""
        self.assert_error("LOAD R8, 1", 1, "нет регистра")
        self.assert_error("LOAD 3, 1", 1, "ожидался регистр")

    def test_bad_number(self):
        """A number must be well-formed."""
        self.assert_error("LOAD R0, abc", 1, "ожидалось число")
        self.assert_error("LOAD R0, 1.5", 1, "ожидалось число")

    def test_missing_brackets(self):
        """Memory operands are written in square brackets."""
        self.assert_error("READ R0, 5", 1, "в []")
        self.assert_error("BITREVERSE R0, R1", 1, "в []")

    def test_field_overflow(self):
        """Operands that do not fit into the field are rejected."""
        self.assert_error("LOAD R0, 33554432", 1, "вне диапазона")
        self.assert_error("LOAD R0, -1", 1, "вне диапазона")
        self.assert_error("READ R0, [67108864]", 1, "вне диапазона")
        self.assert_error("WRITE [R0 + 32768], R1", 1, "вне диапазона")

    def test_maximal_values(self):
        """The largest value of every field is accepted."""
        assemble("LOAD R7, 33554431\nREAD R7, [67108863]\n"
                 "WRITE [R7 + 32767], R7")
