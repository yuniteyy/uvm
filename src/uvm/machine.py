"""Model of the virtual machine: registers, memory and the main loop.

The memory is a single array of bytes that holds both the program and
the data. The program is loaded at the address 0. A memory word is
``WORD_BYTES`` bytes long and is stored in the little-endian order.
"""
from uvm.alu import bit_reverse
from uvm.errors import ExecutionError
from uvm.isa import BYTE_ORDER, REGISTER_COUNT, decode

WORD_BYTES = 4
DEFAULT_MEMORY_SIZE = 1 << 16


class Machine:
    """State of the virtual machine and execution of instructions."""

    def __init__(self, program, memory_size=DEFAULT_MEMORY_SIZE):
        """Load the machine code ``program`` into a fresh memory."""
        if len(program) > memory_size:
            raise ExecutionError(
                f"программа ({len(program)} байт) не помещается в память "
                f"({memory_size} байт)")
        self.memory = bytearray(memory_size)
        self.memory[:len(program)] = program
        self.program_size = len(program)
        self.registers = [0] * REGISTER_COUNT
        self.pc = 0
        self.executed = 0
        self.handlers = {
            "LOAD": self.execute_load,
            "READ": self.execute_read,
            "WRITE": self.execute_write,
            "BITREVERSE": self.execute_bitreverse,
        }

    def check_address(self, address):
        """Check that a whole word fits into the memory at ``address``."""
        if not 0 <= address <= len(self.memory) - WORD_BYTES:
            raise ExecutionError(
                f"адрес {address} вне памяти (размер {len(self.memory)} "
                f"байт)")

    def read_word(self, address):
        """Return the memory word located at ``address``."""
        self.check_address(address)
        chunk = self.memory[address:address + WORD_BYTES]
        return int.from_bytes(chunk, BYTE_ORDER)

    def write_word(self, address, value):
        """Store the word ``value`` into the memory at ``address``."""
        self.check_address(address)
        self.memory[address:address + WORD_BYTES] = value.to_bytes(
            WORD_BYTES, BYTE_ORDER)

    def execute_load(self, operands):
        """LOAD: R[B] = C."""
        self.registers[operands["B"]] = operands["C"]

    def execute_read(self, operands):
        """READ: R[C] = memory[B]."""
        self.registers[operands["C"]] = self.read_word(operands["B"])

    def execute_write(self, operands):
        """WRITE: memory[R[D] + C] = R[B]."""
        address = self.registers[operands["D"]] + operands["C"]
        self.write_word(address, self.registers[operands["B"]])

    def execute_bitreverse(self, operands):
        """BITREVERSE: R[B] = bitreverse(memory[R[C]])."""
        word = self.read_word(self.registers[operands["C"]])
        self.registers[operands["B"]] = bit_reverse(word)

    def step(self):
        """Read, decode and execute the instruction at the counter."""
        instruction = decode(self.memory, self.pc, self.program_size)
        handler = self.handlers.get(instruction.spec.mnemonic)
        if handler is None:
            raise ExecutionError(
                f"команда {instruction.spec.mnemonic} не реализована")
        handler(instruction.operands)
        self.pc += instruction.spec.size
        self.executed += 1

    def run(self):
        """Execute the program up to its end; return the command count."""
        while self.pc < self.program_size:
            self.step()
        return self.executed
