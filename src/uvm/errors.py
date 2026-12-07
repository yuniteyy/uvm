"""Exceptions raised by the assembler and the interpreter."""


class UvmError(Exception):
    """Base class of all errors of the virtual machine tools."""


class ConfigError(UvmError):
    """A command-line parameter has an invalid value."""


class FieldError(UvmError):
    """An operand does not fit into its bit field."""


class AsmError(UvmError):
    """A line of the assembler source is not valid."""

    def __init__(self, line, message):
        """Remember the source line number and format the message."""
        super().__init__(f"строка {line}: {message}")
        self.line = line


class DecodeError(UvmError):
    """Machine code cannot be translated back into an instruction."""


class ExecutionError(UvmError):
    """The program cannot be executed."""
