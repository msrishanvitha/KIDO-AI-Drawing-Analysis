"""
Downloads all three Kaggle-hosted datasets straight into KIDO_Phase2/datasets/,
matching the exact folder structure the notebook expects. ESRA is not included
here — it's pulled live via the Roboflow API inside the notebook (Section 3b).

Setup (one-time):
    pip install kaggle
    # Get your Kaggle API token: https://www.kaggle.com/settings -> "Create New Token"
    # This downloads kaggle.json — place it at ~/.kaggle/kaggle.json (chmod 600)

Usage:
    python scripts/download_datasets.py            # download everything
    python scripts/download_datasets.py --only dap # download just one

Sources (identified by matching your folder structure against public datasets —
verify these still match before relying on them, dataset slugs occasionally change):
    DAP        -> lachin007/drawaperson-handdrawn-sketches-by-children
    KaggleKids -> vishmiperera/children-drawings
    archive    -> serdarciftci/kido-children-drawing-dataset
"""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "KIDO_Phase2")
DATASETS_DIR = os.path.join(BASE, "datasets")

SOURCES = {
    "dap": {
        "slug": "lachin007/drawaperson-handdrawn-sketches-by-children",
        "dest_zip": os.path.join(DATASETS_DIR, "DAP.zip"),
        "extract_to": os.path.join(DATASETS_DIR, "DAP"),
    },
    "kagglekids": {
        "slug": "vishmiperera/children-drawings",
        "dest_zip": os.path.join(DATASETS_DIR, "KaggleKids.zip"),
        "extract_to": os.path.join(DATASETS_DIR, "KaggleKids"),
    },
    "archive": {
        "slug": "serdarciftci/kido-children-drawing-dataset",
        "dest_zip": os.path.join(DATASETS_DIR, "archive.zip"),
        "extract_to": DATASETS_DIR,  # notebook expects Dataset/ directly under datasets/
    },
}


def check_kaggle_cli():
    try:
        subprocess.run(["kaggle", "--version"], capture_output=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("The 'kaggle' CLI isn't installed or configured.")
        print("  pip install kaggle")
        print("  then place your API token at ~/.kaggle/kaggle.json")
        print("  (get one at https://www.kaggle.com/settings -> 'Create New Token')")
        sys.exit(1)


def download_one(name: str, info: dict):
    os.makedirs(DATASETS_DIR, exist_ok=True)
    print(f"\n--- {name} ({info['slug']}) ---")

    if os.path.exists(info["dest_zip"]):
        print(f"  Already downloaded: {info['dest_zip']}")
    else:
        print(f"  Downloading from Kaggle...")
        subprocess.run(
            ["kaggle", "datasets", "download", "-d", info["slug"],
             "-p", DATASETS_DIR, "--force"],
            check=True,
        )
        # Kaggle CLI names the file after the slug's last segment
        downloaded = os.path.join(DATASETS_DIR, info["slug"].split("/")[-1] + ".zip")
        if os.path.exists(downloaded) and downloaded != info["dest_zip"]:
            shutil.move(downloaded, info["dest_zip"])

    print(f"  Extracting to {info['extract_to']} ...")
    os.makedirs(info["extract_to"], exist_ok=True)
    with zipfile.ZipFile(info["dest_zip"], "r") as zf:
        zf.extractall(info["extract_to"])
    print(f"  Done.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=list(SOURCES.keys()), default=None,
                         help="Download just one dataset instead of all three.")
    args = parser.parse_args()

    check_kaggle_cli()

    targets = {args.only: SOURCES[args.only]} if args.only else SOURCES
    for name, info in targets.items():
        download_one(name, info)

    print("\nAll requested datasets are ready under KIDO_Phase2/datasets/.")
    print("ESRA is not downloaded by this script — run Section 3b in the notebook"
          " with your ROBOFLOW_API_KEY set in .env.")


if __name__ == "__main__":
    main()
