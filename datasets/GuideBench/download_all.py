
import argparse
import csv
import subprocess
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "pilot.yaml"


def load_pilot_ids(config_path):
    """Return the GUIDE pilot recording IDs listed under datasets.guidebench.pilot_recordings."""
    import yaml

    config = yaml.safe_load(Path(config_path).read_text())
    return tuple(config["datasets"]["guidebench"]["pilot_recordings"])


def select_pilot_rows(rows, pilot_ids):
    """Keep only the CSV rows for `pilot_ids`; exit with an error if any ID is missing."""
    selected = [row for row in rows if row["video_id"] in pilot_ids]
    missing = set(pilot_ids) - {row["video_id"] for row in selected}
    if missing:
        raise SystemExit(f"Pilot video IDs not found in the URL list: {sorted(missing)}")
    return selected


def main():
    parser = argparse.ArgumentParser(description="Download GuideBench videos from S3 URLs.")
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("videos/video_urls.csv"),
        help="Path to the video URLs CSV (default: videos/video_urls.csv)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("videos/downloaded"),
        help="Directory to save downloaded videos (default: videos/downloaded)",
    )
    parser.add_argument(
        "--pilot",
        action="store_true",
        help="Download only the pilot recordings listed in the config (needs pyyaml)",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        help=f"Config listing the pilot recordings (default: {DEFAULT_CONFIG})",
    )
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)

    with args.csv.open(newline="") as f:
        rows = list(csv.DictReader(f))

    if args.pilot:
        rows = select_pilot_rows(rows, load_pilot_ids(args.config))

    for row in rows:
        video_id = row["video_id"]
        url = row["file_name"]

        filename = Path(urlparse(url).path).name
        output_path = args.output_dir / filename

        if output_path.exists() and output_path.stat().st_size > 0:
            print(f"Skipping {filename} (already exists)")
            continue

        print(f"Downloading {video_id}...")

        subprocess.run([
            "curl",
            "-fL",
            "--retry", "3",
            "-C", "-",
            "-o", str(output_path),
            url,
        ], check=True)

    print("All downloads complete.")


if __name__ == "__main__":
    main()

