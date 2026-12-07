"""Arithmetic and logic unit of the virtual machine."""

WORD_BITS = 32


def bit_reverse(value, width=WORD_BITS):
    """Return ``value`` with the order of its ``width`` bits reversed."""
    bits = format(value, f"0{width}b")
    return int(bits[::-1], 2)
