"""Smoke test of the package layout."""
import unittest

import uvm


class PackageTests(unittest.TestCase):
    """The package can be imported."""

    def test_version(self):
        """The package exposes its version."""
        self.assertTrue(uvm.__version__)
