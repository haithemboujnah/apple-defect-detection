import shutil
from pathlib import Path
from PIL import Image
import imagehash

SRC = Path("data_masked/apple")
DST = Path("data_clean/apple")
THRESH = 6

def hashes(folder):
    return {p: imagehash.phash(Image.open(p)) for p in sorted(Path(folder).glob("*.png"))}

train = list(hashes(SRC / "train" / "good").values())

if DST.exists():
    shutil.rmtree(DST)

removed = 0
for sub in ["val/good", "val/defect", "test/good", "test/defect"]:
    out = DST / sub
    out.mkdir(parents=True, exist_ok=True)
    for p, h in hashes(SRC / sub).items():
        if min(h - t for t in train) <= THRESH:
            removed += 1
        else:
            shutil.copy(p, out / p.name)

print("removed:", removed)
for sub in ["test/good", "test/defect"]:
    print(sub, len(list((DST / sub).glob("*.png"))))