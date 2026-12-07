"""Tests of the arithmetic and logic unit and of BITREVERSE."""
import unittest

from uvm.alu import bit_reverse
from tests.helpers import run_example, run_source, words

SOURCES = (1, 15, 0x12345, 0x1FFFFFF, 0, 0xAAAAAA)


def reference(value):
    """Reverse the 32 bits of ``value`` by a simple loop."""
    result = 0
    for _ in range(32):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result


class BitReverseTests(unittest.TestCase):
    """The function reverses the order of 32 bits."""

    def test_known_values(self):
        """Values with an obvious result."""
        self.assertEqual(bit_reverse(0), 0)
        self.assertEqual(bit_reverse(1), 0x80000000)
        self.assertEqual(bit_reverse(0x80000000), 1)
        self.assertEqual(bit_reverse(0xFFFFFFFF), 0xFFFFFFFF)
        self.assertEqual(bit_reverse(0xF), 0xF0000000)

    def test_matches_loop(self):
        """The result equals the result of a bit-by-bit loop."""
        for value in (3, 100, 0x12345678, 0xDEADBEEF, 0x7FFFFFFF):
            with self.subTest(value=value):
                self.assertEqual(bit_reverse(value), reference(value))

    def test_twice_is_identity(self):
        """Two reversals restore the value."""
        for value in (0, 5, 0xCAFEBABE):
            self.assertEqual(bit_reverse(bit_reverse(value)), value)

    def test_width(self):
        """The width of the word can be changed."""
        self.assertEqual(bit_reverse(0b0011, 4), 0b1100)


class BitReverseProgramTests(unittest.TestCase):
    """Execution of the BITREVERSE command."""

    def test_command(self):
        """BITREVERSE reads memory by a register and fills a register."""
        machine = run_source(
            "LOAD R1, 1\nLOAD R2, 700\nWRITE [R2], R1\n"
            "BITREVERSE R3, [R2]")
        self.assertEqual(machine.registers[3], 0x80000000)
        self.assertEqual(machine.read_word(700), 1)

    def test_pointer_is_register_value(self):
        """The address is the value of the register, not its number."""
        machine = run_source(
            "LOAD R1, 6\nLOAD R4, 800\nWRITE [R4 + 4], R1\n"
            "LOAD R5, 804\nBITREVERSE R6, [R5]")
        self.assertEqual(machine.registers[6], reference(6))

    def test_example_program(self):
        """The example program stores the reversed values in memory."""
        machine = run_example("bitreverse.asm")
        self.assertEqual(words(machine, 0x1000, 6), list(SOURCES))
        self.assertEqual(words(machine, 0x2000, 6),
                         [reference(value) for value in SOURCES])
