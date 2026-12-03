from pathlib import Path
from PIL import Image
from rembg import remove, new_session

SRC = Path("data_prepared/apple")
DST = Path("data_masked/apple")
SIZE = 256
MARGIN = 0.10
session = new_session("u2net")

files = [p for p in SRC.rglob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg"}]
for i, p in enumerate(files):
    out = (DST / p.relative_to(SRC)).with_suffix(".png")
    if out.exists():
        continue
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(p).convert("RGB")
    cut = remove(img, session=session)               # RGBA with transparent background
    bbox = cut.split()[-1].getbbox()                 # bounding box of the apple
    if bbox is None:                                 # nothing detected: keep the original
        img.resize((SIZE, SIZE)).save(out)
        print("no object found:", p)
        continue

    # crop around the apple with a margin, make it square
    l, t, r, b = bbox
    m = int(MARGIN * max(r - l, b - t))
    l, t, r, b = max(l - m, 0), max(t - m, 0), min(r + m, img.width), min(b + m, img.height)
    cut = cut.crop((l, t, r, b))

    side = max(cut.size)
    canvas = Image.new("RGB", (side, side), (128, 128, 128))   # uniform gray
    canvas.paste(cut, ((side - cut.width) // 2, (side - cut.height) // 2), mask=cut.split()[-1])
    canvas.resize((SIZE, SIZE), Image.LANCZOS).save(out)

    if i % 100 == 0:
        print(f"{i}/{len(files)}")