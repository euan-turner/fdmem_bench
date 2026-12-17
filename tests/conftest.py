"""Shared test setup: make the pilot scripts and the GUIDE downloader importable.

Design doc: "Full-duplex audio-visual memory benchmark: spec v1", Pilot plan tab.
External dependencies: pytest.
"""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO_ROOT / "pilot"), str(REPO_ROOT / "datasets" / "GuideBench")]
