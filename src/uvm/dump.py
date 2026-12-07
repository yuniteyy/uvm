"""Memory dump of the virtual machine in the JSON format."""
import json

from uvm.errors import ConfigError
from uvm.machine import WORD_BYTES

FORMAT_WORDS = "words"
FORMAT_BYTES = "bytes"
FORMATS = (FORMAT_WORDS, FORMAT_BYTES)
RANGE_SEPARATOR = ":"
JSON_INDENT = 2
BYTE_STEP = 1


def parse_range(text):
    """Parse ``START:END`` (numbers like ``256`` or ``0x100``).

    Returns the pair ``(start, end)``; the address ``end`` is excluded.
    """
    start_text, separator, end_text = text.partition(RANGE_SEPARATOR)
    if not separator:
        raise ConfigError(f"диапазон '{text}' должен иметь вид НАЧАЛО:КОНЕЦ")
    try:
        start, end = int(start_text, 0), int(end_text, 0)
    except ValueError:
        raise ConfigError(
            f"диапазон '{text}': адреса должны быть числами") from None
    if start < 0 or end <= start:
        raise ConfigError(
            f"диапазон '{text}': нужно 0 <= НАЧАЛО < КОНЕЦ")
    return start, end


def build_dump(machine, start, end, form=FORMAT_WORDS):
    """Return the contents of ``memory[start:end]`` as a dictionary.

    In the ``words`` form every item is a whole word, in the ``bytes``
    form every item is one byte.
    """
    step = WORD_BYTES if form == FORMAT_WORDS else BYTE_STEP
    if end > len(machine.memory):
        raise ConfigError(
            f"диапазон выходит за память (размер {len(machine.memory)})")
    if (end - start) % step:
        raise ConfigError(
            f"длина диапазона должна быть кратна {step} (формат {form})")
    cells = []
    for address in range(start, end, step):
        if step == BYTE_STEP:
            value = machine.memory[address]
        else:
            value = machine.read_word(address)
        cells.append({"address": address, "value": value})
    return {"start": start, "end": end, "format": form, "memory": cells}


def save_dump(path, dump):
    """Write the dump to a JSON file."""
    with open(path, "w", encoding="utf-8") as stream:
        json.dump(dump, stream, indent=JSON_INDENT)
        stream.write("\n")
