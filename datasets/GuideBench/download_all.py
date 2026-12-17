
import argparse
import csv
import subprocess
from pathlib import Path
from urllib.parse import urlparse

PILOT_VIDEO_IDS = (
    "Google_Slides_B_Task_1_8_12_2025_10_56_14",
    "PowerPoint_B_Task_2_8_26_2025_16_36_41",
)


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
        help="Download only the pilot samples: " + ", ".join(PILOT_VIDEO_IDS),
    )
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)

    with args.csv.open(newline="") as f:
        rows = list(csv.DictReader(f))

    if args.pilot:
        rows = [row for row in rows if row["video_id"] in PILOT_VIDEO_IDS]
        missing = set(PILOT_VIDEO_IDS) - {row["video_id"] for row in rows}
        if missing:
            raise SystemExit(f"Pilot video IDs not found in {args.csv}: {sorted(missing)}")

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

