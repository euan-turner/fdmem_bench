"""Load per-machine environment settings from config/machines/<machine>.env.

Purpose: keep machine-specific paths (HF_HOME, data root) and required process settings
(VLLM_PLUGINS) out of code, so the same pipeline runs on alpaca (2x RTX 5090) and scgpu (2x B6000).
Design doc: "Full-duplex audio-visual memory benchmark: spec v1", Pilot plan tab, "Pipeline and data flow".
External dependencies: none beyond the standard library.

Python use:  apply_machine_env("scgpu")  (call before importing huggingface_hub, vllm or nemo,
             which read some of these variables at import time).
Shell use:   eval "$(python3 pilot/machine_env.py scgpu)"
Runs on any system python3 from 3.7, as it is used before the project venvs exist.
"""
from __future__ import annotations

import os
import re
import shlex
import sys
from pathlib import Path

MACHINES_DIR = Path(__file__).resolve().parent.parent / "config" / "machines"
_KEY = re.compile(r"^[A-Z_][A-Z0-9_]*$")


class MachineEnvError(ValueError):
    """A machine env file is missing, malformed, or has a value left empty."""


def load_machine_env(machine: str, machines_dir: Path = MACHINES_DIR) -> dict[str, str]:
    """Return the settings for `machine`, with ~ and $VARS expanded.

    Raises MachineEnvError if the file does not exist, a line is not KEY=VALUE,
    a key repeats, or any value is empty.
    """
    path = machines_dir / f"{machine}.env"
    if not path.is_file():
        known = sorted(p.stem for p in machines_dir.glob("*.env"))
        raise MachineEnvError(f"No machine file {path}. Known machines: {known}")

    settings: dict[str, str] = {}
    for lineno, raw in enumerate(path.read_text().splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if not sep or not _KEY.match(key):
            raise MachineEnvError(f"{path}:{lineno}: expected KEY=VALUE, got {raw!r}")
        if key in settings:
            raise MachineEnvError(f"{path}:{lineno}: {key} is set twice")
        if not value:
            raise MachineEnvError(f"{path}:{lineno}: {key} is empty; set it before using machine {machine!r}")
        settings[key] = os.path.expanduser(os.path.expandvars(value))
    return settings


def apply_machine_env(machine: str, machines_dir: Path = MACHINES_DIR) -> dict[str, str]:
    """Load `machine`'s settings into os.environ, overriding existing values, and return them."""
    settings = load_machine_env(machine, machines_dir)
    os.environ.update(settings)
    return settings


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python pilot/machine_env.py <machine>   (prints export lines for eval)")
    for key, value in load_machine_env(sys.argv[1]).items():
        print(f"export {key}={shlex.quote(value)}")


if __name__ == "__main__":
    main()
