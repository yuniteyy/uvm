"""Tests of the command line of the assembler."""
import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

from uvm.asm_cli import EXIT_FAILURE, EXIT_OK, EXIT_USAGE, main

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
SPEC_ASM = str(EXAMPLES / "spec_tests.asm")


def call(*argv):
    """Run the assembler; return the exit code, stdout and stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class CliTests(unittest.TestCase):
    """Parameters of the assembler are checked."""

    def setUp(self):
        """Create a folder for the result files."""
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.output = os.path.join(self.folder.name, "result.bin")

    def test_test_mode_prints_fields(self):
        """The testing mode prints fields of every instruction."""
        code, out, _ = call(
            "--source", SPEC_ASM, "--output", self.output, "--test")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(out.splitlines(), [
            "A=4, B=3, C=792", "A=11, B=678, C=1",
            "A=14, B=1, C=711, D=6", "A=0, B=5, C=0"])

    def test_missing_source(self):
        """A missing source file is a usage error."""
        code, _, err = call("--source", "no.asm", "--output", self.output)
        self.assertEqual(code, EXIT_USAGE)
        self.assertIn("не найден", err)

    def test_source_is_directory(self):
        """A directory is not a source file."""
        code, _, _ = call("--source", self.folder.name,
                          "--output", self.output)
        self.assertEqual(code, EXIT_USAGE)

    def test_bad_output_folder(self):
        """The folder of the result file must exist."""
        wrong = os.path.join(self.folder.name, "no", "result.bin")
        code, _, err = call("--source", SPEC_ASM, "--output", wrong)
        self.assertEqual(code, EXIT_USAGE)
        self.assertIn("не существует", err)

    def test_output_is_directory(self):
        """A directory cannot be the result file."""
        code, _, _ = call("--source", SPEC_ASM,
                          "--output", self.folder.name)
        self.assertEqual(code, EXIT_USAGE)

    def test_required_parameters(self):
        """Both paths are required."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as context:
                main(["--source", SPEC_ASM])
        self.assertEqual(context.exception.code, EXIT_USAGE)

    def test_assembly_error(self):
        """A syntax error is reported with its line number."""
        source = os.path.join(self.folder.name, "bad.asm")
        Path(source).write_text("LOAD R0, 1\nLOAD R9, 1\n",
                                encoding="utf-8")
        code, _, err = call("--source", source, "--output", self.output)
        self.assertEqual(code, EXIT_FAILURE)
        self.assertIn("строка 2", err)
