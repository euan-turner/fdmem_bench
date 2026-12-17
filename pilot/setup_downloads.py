"""Download every model and dataset the pilot needs, at the commits pinned in config/pilot.yaml.

Purpose: prepare a machine (e.g. scgpu, the 2x B6000 build machine) in one command: the writer, checker,
judge, ASR and TTS models, the pinned dataset repos, and the GUIDE pilot videos, so later stages
can run with HF_HUB_OFFLINE=1.
Design doc: "Full-duplex audio-visual memory benchmark: spec v1", Pilot plan tab,
"Which model does what" and "Pipeline and data flow".
External dependencies: huggingface_hub and pyyaml (pinned in pilot/requirements.txt); Hugging Face
Hub access; curl and S3 access for GUIDE videos (via datasets/GuideBench/download_all.py).
Machine paths (HF_HOME) come from config/machines/<machine>.env.

Silero VAD is not downloaded here: its weights ship inside the silero-vad pip package.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import yaml

from machine_env import apply_machine_env

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = REPO_ROOT / "config" / "pilot.yaml"
GUIDE_DOWNLOADER = REPO_ROOT / "datasets" / "GuideBench" / "download_all.py"


def main():
    parser = argparse.ArgumentParser(description="Download the pilot models and datasets pinned in config/pilot.yaml.")
    parser.add_argument("--machine", required=True, help="Machine name, matching config/machines/<machine>.env")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG,
                        help=f"Pinned model and dataset config (default: {DEFAULT_CONFIG})")
    args = parser.parse_args()

    settings = apply_machine_env(args.machine)
    print(f"Machine {args.machine}: HF_HOME={settings['HF_HOME']}", flush=True)
    from huggingface_hub import snapshot_download  # imported after HF_HOME is set

    config = yaml.safe_load(args.config.read_text())
    for role, spec in config["models"].items():
        print(f"[{role}] {spec['repo']}@{spec['revision']} ({spec['use']})", flush=True)
        path = snapshot_download(repo_id=spec["repo"], revision=spec["revision"])
        print(f"[{role}] ready at {path}", flush=True)

    snapshots = {}
    for name, spec in config["datasets"].items():
        print(f"[{name}] {spec['repo']}@{spec['revision']} ({spec['use']})", flush=True)
        snapshots[name] = Path(snapshot_download(repo_id=spec["repo"], repo_type=spec["repo_type"],
                                                 revision=spec["revision"]))
        print(f"[{name}] ready at {snapshots[name]}", flush=True)

    guide = snapshots["guidebench"]
    subprocess.run([sys.executable, str(GUIDE_DOWNLOADER), "--pilot", "--config", str(args.config),
                    "--csv", str(guide / "videos" / "video_urls.csv"),
                    "--output-dir", str(guide / "videos" / "downloaded")], check=True)

    print(f"All {len(config['models'])} models and {len(config['datasets'])} datasets ready.")


if __name__ == "__main__":
    main()
