"""
Copies a handful of real sample images per class into KIDO_Phase2/datasets/samples/
so a few genuine examples can be committed to the repo (small enough for git,
unlike the full datasets). Run this AFTER download_datasets.py has populated the
full datasets.

Usage:
    python scripts/make_samples.py            # 3 samples per class (default)
    python scripts/make_samples.py --n 5       # 5 samples per class
"""
import argparse
import os
import shutil

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "KIDO_Phase2")
DATASETS_DIR = os.path.join(BASE, "datasets")
SAMPLES_DIR = os.path.join(DATASETS_DIR, "samples")

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".gif"}

# (source folder relative to datasets/, destination name under samples/)
CLASS_SOURCES = {
    "kagglekids": {
        "angry": "KaggleKids/NewArts2/NewArts2/Angry",
        "fear": "KaggleKids/NewArts2/NewArts2/Fear",
        "happy": "KaggleKids/NewArts2/NewArts2/Happy",
        "sad": "KaggleKids/NewArts2/NewArts2/Sad",
    },
    "dap": {
        f"age_{age}": f"DAP/Resized_color256x512/{age}"
        for age in range(4, 12)
    },
    "archive": {
        "emotion": "Dataset/Images/Emotion",
        "education": "Dataset/Images/Education",
        "gender": "Dataset/Images/Gender",
    },
}


def copy_n_samples(src_dir: str, dst_dir: str, n: int) -> int:
    if not os.path.isdir(src_dir):
        return 0
    os.makedirs(dst_dir, exist_ok=True)
    count = 0
    for fname in sorted(os.listdir(src_dir)):
        if count >= n:
            break
        if os.path.splitext(fname)[1].lower() in IMG_EXTS:
            shutil.copy2(os.path.join(src_dir, fname), os.path.join(dst_dir, fname))
            count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=3, help="Samples per class (default: 3)")
    args = parser.parse_args()

    total = 0
    for dataset, classes in CLASS_SOURCES.items():
        for label, rel_path in classes.items():
            src = os.path.join(DATASETS_DIR, rel_path)
            dst = os.path.join(SAMPLES_DIR, dataset, label)
            n_copied = copy_n_samples(src, dst, args.n)
            if n_copied:
                print(f"  {dataset}/{label}: copied {n_copied} sample(s)")
                total += n_copied

    print(f"\n{total} sample images copied into {SAMPLES_DIR}")
    print("These are small enough to commit — .gitignore already allows datasets/samples/")


if __name__ == "__main__":
    main()
