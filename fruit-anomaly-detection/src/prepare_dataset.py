
import random
import shutil
from pathlib import Path
from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

RAW = Path("data_raw")
OUT = Path("data_prepared")

SIZE = 256
SEED = 42
EXTS = {".jpg", ".jpeg", ".png", ".heic"}

random.seed(SEED)


def process(src, dst):
    img = Image.open(src)
    img = ImageOps.exif_transpose(img).convert("RGB")

    w, h = img.size
    s = min(w, h)

    left = (w - s) // 2
    top = (h - s) // 2

    img = img.crop((left, top, left + s, top + s))
    img = img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)

    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst)


def list_images(folder):
    return sorted(
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in EXTS
    )


def split_images(images, ratios):
    images = images.copy()
    random.shuffle(images)

    n = len(images)
    n_train = int(n * ratios[0])
    n_val = int(n * ratios[1])

    return {
        "train": images[:n_train],
        "val": images[n_train:n_train + n_val],
        "test": images[n_train + n_val:]
    }


def main():
    if not RAW.exists():
        raise FileNotFoundError("data_raw folder not found!")

    # Delete only the generated output directory.
    if OUT.exists():
        shutil.rmtree(OUT)

    for fruit_dir in sorted(RAW.iterdir()):
        if not fruit_dir.is_dir():
            continue

        fruit = fruit_dir.name.lower()

        good_folder = fruit_dir / "good"
        defect_folder = fruit_dir / "defect"

        if not good_folder.exists() or not defect_folder.exists():
            print(f"Skipping {fruit}: missing good/defect folder")
            continue

        good_images = list_images(good_folder)

        # 70% train, 15% validation, 15% test
        good_splits = split_images(good_images, (0.70, 0.15, 0.15))

        for split, images in good_splits.items():
            for i, src in enumerate(images):
                dst = OUT / fruit / split / "good" / f"good_{i:04d}.png"
                process(src, dst)

        # Split defective images: 50% validation, 50% test
        defect_images = list_images(defect_folder)
        random.shuffle(defect_images)

        n_val = len(defect_images) // 2

        defect_splits = {
            "val": defect_images[:n_val],
            "test": defect_images[n_val:]
        }

        for split, images in defect_splits.items():
            for i, src in enumerate(images):
                dst = OUT / fruit / split / "defect" / f"defect_{i:04d}.png"
                process(src, dst)

        print(f"\n--- {fruit.upper()} ---")
        print(f"Good train: {len(good_splits['train'])}")
        print(f"Good val:   {len(good_splits['val'])}")
        print(f"Good test:  {len(good_splits['test'])}")
        print(f"Defect val: {len(defect_splits['val'])}")
        print(f"Defect test:{len(defect_splits['test'])}")

    print("\nDataset preparation completed!")


if __name__ == "__main__":
    main()
