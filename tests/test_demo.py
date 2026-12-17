"""Tests for the defense menu, real UVM executions and custom inputs."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from uvm import demo


class DemoTests(unittest.TestCase):
    """The shortcuts exercise the original assembler and interpreter."""

    def setUp(self):
        """Keep generated binaries and dumps outside the project."""
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.out = Path(self.folder.name)
        override = patch.object(demo, "OUT", self.out)
        override.start()
        self.addCleanup(override.stop)

    def capture(self, args):
        """Capture the real output and status of a demonstration."""
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            status = demo.main(args)
        return status, output.getvalue()

    def values(self, name):
        """Load values from a generated JSON dump."""
        dump = json.loads((self.out / f"{name}.json").read_text())
        return demo.dump_words(dump)

    def test_fields(self):
        """Show actual fields from the specification."""
        status, output = self.capture(["fields"])
        self.assertEqual(status, 0)
        self.assertIn("LOAD: A=4, B=3, C=792", output)
        self.assertIn("WRITE: A=14, B=1, C=711, D=6", output)

    def test_binary(self):
        """Stage 2 creates exactly the specification's bytes."""
        status, output = self.capture(["binary"])
        self.assertEqual(status, 0)
        self.assertIn("15 байт", output)
        data = (self.out / "spec.bin").read_bytes()
        expected = bytes.fromhex("34 8C 01 00 6B 2A 00 40 00 9E 63 81 01 50 00")
        self.assertEqual(data, expected)

    def test_copy(self):
        """Stage 3 produces two equal actual memory dumps."""
        status, output = self.capture(["copy"])
        self.assertEqual(status, 0)
        self.assertIn("Массивы совпадают: да", output)
        expected = list(range(11, 89, 11))
        self.assertEqual(self.values("copy_source"), expected)
        self.assertEqual(self.values("copy_target"), expected)

    def test_alu(self):
        """Stage 4 uses the actual BITREVERSE instruction."""
        status, output = self.capture(["alu"])
        self.assertEqual(status, 0)
        self.assertIn("0x80000000", output)
        self.assertEqual(self.values("bitreverse")[:2],
                         [2147483648, 4026531840])

    def test_vectors(self):
        """All three original vectors are assembled and executed."""
        status, _ = self.capture(["vectors"])
        self.assertEqual(status, 0)
        for number in (1, 2, 3):
            self.assertEqual(len(self.values(f"vector_{number}")), 10)
        self.assertEqual(self.values("vector_1")[:3],
                         [2147483648, 1073741824, 3221225472])
        self.assertEqual(self.values("vector_3")[-1], 0xFFFFFE00)

    def test_single_vector(self):
        """An individual vector shortcut writes only its own output."""
        status, _ = self.capture(["vector2"])
        self.assertEqual(status, 0)
        self.assertEqual(len(self.values("vector_2")), 10)
        self.assertFalse((self.out / "vector_1.json").exists())

    def test_custom_values(self):
        """Custom values become real machine code and a JSON dump."""
        with patch("builtins.input", return_value="1, 15, 0xF0"):
            status, output = self.capture(["custom"])
        self.assertEqual(status, 0)
        self.assertEqual(self.values("custom"),
                         [0x80000000, 0xF0000000, 0x0F000000])
        self.assertIn("BITREVERSE R2, [R1]", output)
        self.assertTrue((self.out / "custom.bin").exists())

    def test_invalid_values(self):
        """Invalid LOAD operands are rejected, without generating code."""
        for value in ("-1", "abc", "33554432", "1 " * 11):
            with self.subTest(value=value):
                with patch("builtins.input", return_value=value):
                    status, _ = self.capture(["custom"])
                self.assertEqual(status, 1)
                self.assertFalse((self.out / "custom.bin").exists())

    def test_custom_code(self):
        """User-written assembly is compiled and executed by both CLIs."""
        replies = ["LOAD R7, 0x1000", "LOAD R1, 15", "WRITE [R7], R1",
                   "BITREVERSE R2, [R7]", "WRITE [R7], R2", "", ""]
        with patch("builtins.input", side_effect=replies):
            status, output = self.capture(["code"])
        self.assertEqual(status, 0)
        self.assertEqual(self.values("custom_code"), [0xF0000000])
        self.assertIn("4026531840", output)

    def test_errors(self):
        """The error demo triggers real assembler exceptions."""
        status, output = self.capture(["errors"])
        self.assertEqual(status, 0)
        self.assertIn("неизвестная команда", output)
        self.assertIn("нет регистра", output)

    def test_menu(self):
        """Menu selection works and returns to menu before exit."""
        with patch("builtins.input", side_effect=["2", "", "0"]):
            status, output = self.capture([])
        self.assertEqual(status, 0)
        self.assertIn("15 байт", output)
        self.assertTrue((self.out / "spec.bin").exists())

    def test_test_shortcut(self):
        """Real test runner exit code is propagated."""
        with patch("uvm.demo.subprocess.run") as runner:
            runner.return_value.returncode = 1
            status, _ = self.capture(["test"])
        self.assertEqual(status, 1)
        self.assertIn("unittest", runner.call_args.args[0])

    def test_original_cli(self):
        """Original asm/vm arguments still use the real original CLI."""
        path = self.out / "original.bin"
        args = ["asm", "--source", str(demo.EXAMPLES / "spec_tests.asm"),
                "--output", str(path), "--test"]
        status, output = self.capture(args)
        self.assertEqual(status, 0)
        self.assertIn("0x34, 0x8C, 0x01, 0x00", output)
        self.assertEqual(path.stat().st_size, 15)
