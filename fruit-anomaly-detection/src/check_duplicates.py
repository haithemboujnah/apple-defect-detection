from pathlib import Path
from PIL import Image
import imagehash

ROOT = Path("data_masked/apple")
THRESH = 6   # max Hamming distance to call two images near-identical

def hashes(folder):
    return {p: imagehash.phash(Image.open(p)) for p in sorted(Path(folder).glob("*.png"))}

train = hashes(ROOT / "train" / "good")
test = {}
for sub in ["val/good", "val/defect", "test/good", "test/defect"]:
    test.update(hashes(ROOT / sub))

leaks = []
for tp, th in test.items():
    d, best = min(((th - h), p) for p, h in train.items())[0], None
    if d <= THRESH:
        leaks.append((tp, d))

print(f"train: {len(train)}, eval: {len(test)}")
print(f"eval images with a near-duplicate in train: {len(leaks)}")
for p, d in leaks[:15]:
    print(d, p)