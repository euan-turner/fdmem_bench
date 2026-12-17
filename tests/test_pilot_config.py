"""Tests for config/pilot.yaml pins and the GUIDE pilot selection in datasets/GuideBench/download_all.py.

Design doc: "Full-duplex audio-visual memory benchmark: spec v1", Pilot plan tab, "Which model does what".
External dependencies: pytest, pyyaml.
"""
import re
from pathlib import Path

import pytest
import yaml

from download_all import DEFAULT_CONFIG, load_pilot_ids, select_pilot_rows

CONFIG = yaml.safe_load(Path(DEFAULT_CONFIG).read_text())
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")


@pytest.mark.parametrize("section", ["models", "datasets"])
def test_every_entry_is_pinned_to_a_full_commit(section):
    for name, spec in CONFIG[section].items():
        assert spec["repo"] and spec["use"], name
        assert FULL_SHA.match(spec["revision"]), f"{name}: {spec['revision']!r} is not a full commit hash"


def test_pipeline_roles_are_present():
    assert set(CONFIG["models"]) == {"writer", "checker", "judge", "asr", "tts"}


def test_pilot_ids_come_from_config():
    assert load_pilot_ids(DEFAULT_CONFIG) == (
        "Google_Slides_B_Task_1_8_12_2025_10_56_14",
        "PowerPoint_B_Task_2_8_26_2025_16_36_41",
    )


def test_select_pilot_rows_keeps_only_pilot_ids():
    rows = [{"video_id": "a", "file_name": "u1"}, {"video_id": "b", "file_name": "u2"}]
    assert select_pilot_rows(rows, ("b",)) == [{"video_id": "b", "file_name": "u2"}]


def test_select_pilot_rows_fails_on_missing_id():
    with pytest.raises(SystemExit, match="c"):
        select_pilot_rows([{"video_id": "a", "file_name": "u1"}], ("a", "c"))
