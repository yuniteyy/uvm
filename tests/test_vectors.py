"""Tests of the final task: bitreverse over a vector of 10 elements."""
import unittest

from tests.helpers import run_example, words
from tests.test_alu import reference

VECTOR_BASE = 0x1000
VECTOR_LENGTH = 10
INITIAL = {
    "vector_1.asm": list(range(1, 11)),
    "vector_2.asm": [1 << power for power in range(10)],
    "vector_3.asm": [0, 0x1FFFFFF, 0xAAAAAA, 0x555555, 0xFF00FF,
                     0x123456, 0x1, 0xF0F0F, 0x1000000, 0x7FFFFF],
}
EXPECTED_3 = [0, 0xFFFFFF80, 0x55555500, 0xAAAAAA00, 0xFF00FF00,
              0x6A2C4800, 0x80000000, 0xF0F0F000, 0x80, 0xFFFFFE00]


class VectorTests(unittest.TestCase):
    """The vector is replaced by its bit-reversed elements."""

    def test_vectors(self):
        """Every example turns each element into its reverse."""
        for name, initial in INITIAL.items():
            with self.subTest(example=name):
                machine = run_example(name)
                self.assertEqual(
                    words(machine, VECTOR_BASE, VECTOR_LENGTH),
                    [reference(value) for value in initial])

    def test_fixed_result(self):
        """The result of the third example is known in advance."""
        machine = run_example("vector_3.asm")
        self.assertEqual(
            words(machine, VECTOR_BASE, VECTOR_LENGTH), EXPECTED_3)

    def test_instruction_count(self):
        """Fill (2 per element), 1 base load, 3 commands per element."""
        machine = run_example("vector_1.asm")
        self.assertEqual(machine.executed, 1 + 2 * 10 + 3 * 10)

    def test_neighbours_untouched(self):
        """Memory around the vector keeps its zero values."""
        machine = run_example("vector_2.asm")
        self.assertEqual(machine.read_word(VECTOR_BASE - 4), 0)
        self.assertEqual(machine.read_word(VECTOR_BASE + 40), 0)
