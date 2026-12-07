"""Text representation of instructions for the testing mode."""


def format_fields(instruction):
    """Return fields and values like ``A=4, B=3, C=792``."""
    return ", ".join(
        f"{name}={value}" for name, value in instruction.fields())


def format_bytes(data):
    """Return bytes like ``0x34, 0x8C, 0x01, 0x00``."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
