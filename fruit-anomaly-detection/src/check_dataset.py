from pathlib import Path

ROOT = Path("data_raw")
FRUITS = ["apple", "banana", "lime"]

total = 0

for fruit in FRUITS:
    print(f"\n--- {fruit.upper()} ---")

    for category in ["good", "defect"]:
        folder = ROOT / fruit / category

        if not folder.exists():
            print(f"ERROR: Missing folder: {folder}")
            continue

        images = [
            p for p in folder.iterdir()
            if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".heic"}
        ]

        count = len(images)
        total += count
        print(f"{category}: {count} images")

print(f"\nTotal images: {total}")
