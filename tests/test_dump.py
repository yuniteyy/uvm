"""Tests of the memory dump."""
import json
import os
import tempfile
import unittest

from uvm.dump import build_dump, parse_range, save_dump
from uvm.errors import ConfigError
from uvm.machine import Machine


class RangeTests(unittest.TestCase):
    """The range of addresses is parsed and checked."""

    def test_valid(self):
        """Decimal and hexadecimal numbers are accepted."""
        self.assertEqual(parse_range("0x100:0x140"), (256, 320))
        self.assertEqual(parse_range("0:8"), (0, 8))

    def test_invalid(self):
        """Malformed ranges are rejected."""
        for text in ("5", "a:b", "8:8", "9:3", "-1:4", ":", "1:"):
            with self.subTest(text=text):
                with self.assertRaises(ConfigError):
                    parse_range(text)


class DumpTests(unittest.TestCase):
    """The dump holds the requested part of the memory."""

    def setUp(self):
        """Create a machine with two words in its memory."""
        self.machine = Machine(b"", 64)
        self.machine.write_word(8, 0x01020304)
        self.machine.write_word(12, 5)

    def test_words(self):
        """Words are the default dump items."""
        dump = build_dump(self.machine, 8, 16)
        self.assertEqual(dump["memory"], [
            {"address": 8, "value": 0x01020304},
            {"address": 12, "value": 5}])

    def test_bytes(self):
        """Bytes can be dumped instead of words."""
        dump = build_dump(self.machine, 8, 12, "bytes")
        self.assertEqual([item["value"] for item in dump["memory"]],
                         [4, 3, 2, 1])

    def test_word_range_length(self):
        """The length for words must be a multiple of the word size."""
        with self.assertRaises(ConfigError):
            build_dump(self.machine, 8, 11)

    def test_range_outside_memory(self):
        """The range must lie inside the memory."""
        with self.assertRaises(ConfigError):
            build_dump(self.machine, 60, 68)

    def test_json_file(self):
        """The dump is saved as a valid JSON document."""
        dump = build_dump(self.machine, 8, 16)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "dump.json")
            save_dump(path, dump)
            with open(path, encoding="utf-8") as stream:
                self.assertEqual(json.load(stream), dump)
