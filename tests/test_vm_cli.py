"""Tests of the command line of the interpreter."""
import contextlib
import io
import json
import os
import tempfile
import unittest

from uvm.asm_cli import main as asm_main
from uvm.vm_cli import EXIT_FAILURE, EXIT_OK, EXIT_USAGE, main
from tests.helpers import EXAMPLES


def call(main_function, *argv):
    """Run a tool; return the exit code, stdout and stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main_function(list(argv))
    return code, out.getvalue(), err.getvalue()


class VmCliTests(unittest.TestCase):
    """Parameters of the interpreter and the produced dump."""

    def setUp(self):
        """Assemble the array copying program into a temp folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.binary = os.path.join(self.folder, "copy.bin")
        self.dump = os.path.join(self.folder, "dump.json")
        code, _, _ = call(
            asm_main, "--source", str(EXAMPLES / "copy_array.asm"),
            "--output", self.binary)
        self.assertEqual(code, EXIT_OK)

    def run_vm(self, *extra):
        """Run the interpreter with the copying program."""
        return call(main, "--program", self.binary, "--dump", self.dump,
                    *extra)

    def test_dump_of_copy(self):
        """The copy of the array appears in the JSON dump."""
        code, out, _ = self.run_vm("--range", "0x2000:0x2020")
        self.assertEqual(code, EXIT_OK)
        self.assertIn("Выполнено команд: 34", out)
        with open(self.dump, encoding="utf-8") as stream:
            data = json.load(stream)
        self.assertEqual(
            [item["value"] for item in data["memory"]],
            [11, 22, 33, 44, 55, 66, 77, 88])

    def test_bytes_format(self):
        """The dump can contain single bytes."""
        code, _, _ = self.run_vm(
            "--range", "0x2000:0x2004", "--format", "bytes")
        self.assertEqual(code, EXIT_OK)
        with open(self.dump, encoding="utf-8") as stream:
            data = json.load(stream)
        self.assertEqual([item["value"] for item in data["memory"]],
                         [11, 0, 0, 0])

    def test_missing_program(self):
        """A missing program file is a usage error."""
        code, _, err = call(main, "--program", "no.bin", "--dump",
                            self.dump, "--range", "0:4")
        self.assertEqual(code, EXIT_USAGE)
        self.assertIn("не найден", err)

    def test_bad_parameters(self):
        """Wrong range, dump path and memory size are usage errors."""
        cases = (
            ("--range", "4:0"),
            ("--range", "x"),
            ("--range", "0:5"),
            ("--range", "0:4", "--memory-size", "0"),
            ("--range", "0:70000"),
        )
        for extra in cases:
            with self.subTest(extra=extra):
                self.assertEqual(self.run_vm(*extra)[0], EXIT_USAGE)
        wrong = os.path.join(self.folder, "no", "dump.json")
        code, _, _ = call(main, "--program", self.binary, "--dump", wrong,
                          "--range", "0:4")
        self.assertEqual(code, EXIT_USAGE)

    def test_small_memory(self):
        """A program that does not fit into memory is an error."""
        code, _, err = self.run_vm("--range", "0:4", "--memory-size", "16")
        self.assertEqual(code, EXIT_FAILURE)
        self.assertIn("не помещается", err)
