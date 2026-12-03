import base64, io, json, tempfile, warnings
warnings.filterwarnings("ignore")
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from rembg import remove, new_session
from matplotlib import colormaps
from anomalib.engine import Engine
from anomalib.models import Patchcore
from anomalib.data import PredictDataset

ROOT = Path(__file__).resolve().parents[2]
CHECKPOINT = (
    ROOT
    / "results"
    / "patchcore_masked"
    / "apple"
    / "Patchcore"
    / "apple_masked"
    / "latest"
    / "weights"
    / "lightning"
    / "model.ckpt"
)

print("=" * 50)
print("APPLE INSPECTOR CONFIGURATION")
print("PROJECT ROOT:", ROOT)
print("CHECKPOINT:", CHECKPOINT)
print("CHECKPOINT EXISTS:", CHECKPOINT.exists())
print("=" * 50)

if not CHECKPOINT.exists():
    raise FileNotFoundError(
        f"PatchCore checkpoint not found: {CHECKPOINT}"
    )

CFG = json.loads(
    (ROOT / "threshold.json").read_text(encoding="utf-8")
)

THRESHOLD = float(CFG["threshold"])
MARGIN = float(CFG.get("borderline_margin", 0.10))

print("Threshold:", THRESHOLD)
print("Checkpoint:", CHECKPOINT)
print("Checkpoint exists:", CHECKPOINT.exists())
SIZE, CROP_MARGIN = 256, 0.10


def preprocess(img: Image.Image) -> Image.Image | None:
    """Same steps as remove_background.py. Returns None if no apple is found."""
    img = ImageOps.exif_transpose(img).convert("RGB")   # phone photos are rotated by EXIF
    cut = remove(img, session=_session)
    bbox = cut.split()[-1].getbbox()
    if bbox is None:
        return None
    l, t, r, b = bbox
    m = int(CROP_MARGIN * max(r - l, b - t))
    l, t = max(l - m, 0), max(t - m, 0)
    r, b = min(r + m, img.width), min(b + m, img.height)
    cut = cut.crop((l, t, r, b))
    side = max(cut.size)
    canvas = Image.new("RGB", (side, side), (128, 128, 128))
    canvas.paste(cut, ((side - cut.width) // 2, (side - cut.height) // 2),
                 mask=cut.split()[-1])
    return canvas.resize((SIZE, SIZE), Image.LANCZOS)


def to_b64(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


_session = new_session("u2net")
_model = Patchcore(backbone="wide_resnet50_2", layers=["layer2", "layer3"])
_engine = Engine(logger=False, enable_progress_bar=False)  # remove these two args if Anomalib complains


class AppleInspector:
    def predict(self, data: bytes) -> dict:
        img = preprocess(Image.open(io.BytesIO(data)))
        if img is None:
            raise ValueError("No apple detected in the image")

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "apple.png"
            img.save(path)
            preds = _engine.predict(model=_model,
                                    dataset=PredictDataset(path=path, image_size=(SIZE, SIZE)),
                                    ckpt_path=str(CHECKPOINT))
        b = preds[0]
        score = getattr(b, "pred_score", None)
        amap = getattr(b, "anomaly_map", None)
        if score is None:                                   # Anomalib 1.x returns dicts
            score, amap = b["pred_scores"], b["anomaly_maps"]
        score = float(score.flatten()[0])
        amap = np.clip(amap.squeeze().cpu().numpy(), 0, 1)

        heat = (colormaps["jet"](amap)[..., :3] * 255).astype(np.uint8)
        overlay = (0.55 * np.asarray(img) + 0.45 * heat).astype(np.uint8)

        defective = score >= THRESHOLD
        borderline = abs(score - THRESHOLD) <= MARGIN * THRESHOLD
        return {
            "label": "defective" if defective else "healthy",
            "borderline": borderline,
            "score": round(score, 4),
            "threshold": THRESHOLD,
            "processed_image": to_b64(img),
            "heatmap": to_b64(Image.fromarray(heat)),
            "overlay": to_b64(Image.fromarray(overlay)),
        }