"""Smoke test: the environment is set up and the package is importable."""

import sys
from pathlib import Path

import wsd_agent


def test_python_version_is_3_12():
    assert sys.version_info[:2] == (3, 12)


def test_package_is_imported_from_src_layout():
    package_dir = Path(wsd_agent.__file__).resolve().parent
    assert package_dir.name == "wsd_agent"
    assert package_dir.parent.name == "src"
