"""Download every model the pilot pipeline needs, at the commits pinned in config/pilot.yaml.

Purpose: prepare a machine (e.g. the 2x B6000 build machine) with the writer, checker, judge,
ASR and TTS models, so later stages can run with HF_HUB_OFFLINE=1.
Design doc: "Full-duplex audio-visual memory benchmark: spec v1", Pilot plan tab,
"Which model does what" and "Pipeline and data flow".
External dependencies: huggingface_hub and pyyaml (both pinned in pilot/requirements.txt);
Hugging Face Hub access; models are stored in the cache at $HF_HOME (or the default cache).

Silero VAD is not downloaded here: its weights ship inside the silero-vad pip package.
"""
import argparse
from pathlib import Path

import yaml
from huggingface_hub import snapshot_download

DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "pilot.yaml"


def main():
    parser = argparse.ArgumentParser(description="Download the pilot models pinned in config/pilot.yaml.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG,
                        help=f"Pinned model config (default: {DEFAULT_CONFIG})")
    args = parser.parse_args()

    models = yaml.safe_load(args.config.read_text())["models"]
    for role, spec in models.items():
        print(f"[{role}] {spec['repo']}@{spec['revision']} ({spec['use']})", flush=True)
        path = snapshot_download(repo_id=spec["repo"], revision=spec["revision"])
        print(f"[{role}] ready at {path}", flush=True)

    print(f"All {len(models)} models ready.")


if __name__ == "__main__":
    main()
