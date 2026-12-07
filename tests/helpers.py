"""Helpers shared by the tests."""
from pathlib import Path

from uvm.assembler import assemble
from uvm.isa import encode_program
from uvm.machine import Machine

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def machine_for(source):
    """Assemble ``source`` and return a machine with the program."""
    return Machine(encode_program(assemble(source)))


def run_source(source):
    """Assemble and execute ``source``; return the finished machine."""
    machine = machine_for(source)
    machine.run()
    return machine


def run_example(name):
    """Execute the example program ``name``; return the machine."""
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    return run_source(text)


def words(machine, start, count):
    """Return ``count`` memory words beginning at ``start``."""
    return [machine.read_word(start + 4 * index) for index in range(count)]
