"""Tests for pilot/machine_env.py: parsing, validation, and consistency of the machine files.

Design doc: "Full-duplex audio-visual memory benchmark: spec v1", Pilot plan tab, "Pipeline and data flow".
External dependencies: pytest.
"""
import os

import pytest

from machine_env import MACHINES_DIR, MachineEnvError, apply_machine_env, load_machine_env


def write_env(tmp_path, name, text):
    (tmp_path / f"{name}.env").write_text(text)
    return tmp_path


def test_parses_keys_and_skips_comments(tmp_path):
    d = write_env(tmp_path, "m", "# comment\n\nA=1\nB = two words \n")
    assert load_machine_env("m", d) == {"A": "1", "B": "two words"}


def test_expands_home_and_vars(tmp_path, monkeypatch):
    monkeypatch.setenv("FDMEM_TEST_BASE", "/data")
    d = write_env(tmp_path, "m", "A=~/x\nB=$FDMEM_TEST_BASE/y\n")
    assert load_machine_env("m", d) == {"A": os.path.expanduser("~/x"), "B": "/data/y"}


@pytest.mark.parametrize("text, message", [
    ("A=\n", "A is empty"),
    ("not a pair\n", "expected KEY=VALUE"),
    ("lower=1\n", "expected KEY=VALUE"),
    ("A=1\nA=2\n", "A is set twice"),
])
def test_rejects_bad_files(tmp_path, text, message):
    d = write_env(tmp_path, "m", text)
    with pytest.raises(MachineEnvError, match=message):
        load_machine_env("m", d)


def test_unknown_machine_lists_known_ones(tmp_path):
    d = write_env(tmp_path, "known", "A=1\n")
    with pytest.raises(MachineEnvError, match="known"):
        load_machine_env("missing", d)


def test_apply_overrides_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("FDMEM_TEST_KEY", "old")
    d = write_env(tmp_path, "m", "FDMEM_TEST_KEY=new\n")
    apply_machine_env("m", d)
    assert os.environ["FDMEM_TEST_KEY"] == "new"


def test_machine_files_define_the_same_keys():
    def keys(path):
        lines = [line.strip() for line in path.read_text().splitlines()]
        return {line.partition("=")[0] for line in lines if line and not line.startswith("#")}

    files = sorted(MACHINES_DIR.glob("*.env"))
    assert len(files) >= 2
    assert all(keys(f) == keys(files[0]) for f in files), {f.name: keys(f) for f in files}
