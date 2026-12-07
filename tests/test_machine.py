"""Tests of the model of the virtual machine."""
import unittest

from uvm.assembler import assemble
from uvm.errors import DecodeError, ExecutionError
from uvm.isa import encode_program
from uvm.machine import Machine
from tests.helpers import machine_for, run_source, words


class MemoryTests(unittest.TestCase):
    """Reading and writing of memory words."""

    def test_little_endian_word(self):
        """A word is stored with the lowest byte first."""
        machine = Machine(b"", 16)
        machine.write_word(4, 0x11223344)
        self.assertEqual(list(machine.memory[4:8]), [0x44, 0x33, 0x22, 0x11])
        self.assertEqual(machine.read_word(4), 0x11223344)

    def test_unaligned_word(self):
        """Words may start at any address."""
        machine = Machine(b"", 16)
        machine.write_word(1, 0xAABBCCDD)
        self.assertEqual(machine.read_word(1), 0xAABBCCDD)

    def test_bounds(self):
        """Access outside the memory is an error."""
        machine = Machine(b"", 16)
        for address in (-1, 13, 16, 1000):
            with self.subTest(address=address):
                with self.assertRaises(ExecutionError):
                    machine.read_word(address)
                with self.assertRaises(ExecutionError):
                    machine.write_word(address, 1)
        machine.write_word(12, 5)

    def test_program_too_large(self):
        """A program must fit into the memory."""
        with self.assertRaises(ExecutionError):
            Machine(bytes(10), 8)

    def test_program_in_memory(self):
        """The program is placed at the beginning of the same memory."""
        data = encode_program(assemble("LOAD R1, 5"))
        machine = Machine(data, 32)
        self.assertEqual(bytes(machine.memory[:len(data)]), data)


class InstructionTests(unittest.TestCase):
    """Execution of the load, read and write commands."""

    def test_load(self):
        """LOAD puts the constant into the register."""
        machine = run_source("LOAD R3, 792\nLOAD R7, 33554431")
        self.assertEqual(machine.registers[3], 792)
        self.assertEqual(machine.registers[7], 33554431)
        self.assertEqual(machine.executed, 2)

    def test_write_then_read(self):
        """WRITE stores a register, READ loads it back."""
        machine = run_source(
            "LOAD R1, 99\nLOAD R2, 1000\nWRITE [R2 + 8], R1\n"
            "READ R5, [1008]")
        self.assertEqual(machine.read_word(1008), 99)
        self.assertEqual(machine.registers[5], 99)

    def test_write_without_offset(self):
        """The register address is used when the offset is absent."""
        machine = run_source("LOAD R1, 7\nLOAD R2, 500\nWRITE [R2], R1")
        self.assertEqual(machine.read_word(500), 7)

    def test_registers_start_from_zero(self):
        """Registers are zero before the program starts."""
        machine = run_source("WRITE [R0 + 600], R4")
        self.assertEqual(machine.read_word(600), 0)

    def test_empty_program(self):
        """A program without commands does nothing."""
        machine = Machine(b"", 16)
        self.assertEqual(machine.run(), 0)

    def test_read_outside_memory(self):
        """A bad address stops the program with an error."""
        machine = machine_for("READ R0, [67108863]")
        with self.assertRaises(ExecutionError):
            machine.run()

    def test_bad_machine_code(self):
        """Unknown operation codes are reported."""
        machine = Machine(bytes([0x0F, 0, 0, 0]), 16)
        with self.assertRaises(DecodeError):
            machine.run()

    def test_copy_array(self):
        """Example: words are copied between two addresses."""
        machine = run_source(
            "LOAD R1, 5\nLOAD R2, 6\nWRITE [R0 + 300], R1\n"
            "WRITE [R0 + 304], R2\nREAD R3, [300]\nREAD R4, [304]\n"
            "WRITE [R0 + 400], R3\nWRITE [R0 + 404], R4")
        self.assertEqual(words(machine, 400, 2), [5, 6])
