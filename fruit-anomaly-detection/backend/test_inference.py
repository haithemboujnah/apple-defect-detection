
import base64
import io
import tempfile
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

import numpy as np
from PIL import Image, ImageOps
from rembg import remove, new_session
from matplotlib import colormaps

from anomalib.engine import Engine
from anomalib.models import Patchcore
from anomalib.data import PredictDataset


# Project paths
ROOT = Path(__file__).resolve().parents[2]

CHECKPOINT = (
    ROOT
    / "results"
    / "patchcore"
    / "apple"
    / "Patchcore"
    / "apple_quality"
    / "v1"
    / "weights"
    / "lightning"
    / "model.ckpt"
)

THRESHOLD = 0.50  # Replace with your experimentally calibrated threshold
MARGIN = 0.10

SIZE = 256
CROP_MARGIN = 0.10


def preprocess(img: Image.Image):
    img = ImageOps.exif_transpose(img).convert("RGB")

    cut = remove(img, session=_session)

    bbox = cut.split()[-1].getbbox()

    if bbox is None:
        return None

    l, t, r, b = bbox

    m = int(CROP_MARGIN * max(r - l, b - t))

    l = max(l - m, 0)
    t = max(t - m, 0)
    r = min(r + m, img.width)
    b = min(b + m, img.height)

    cut = cut.crop((l, t, r, b))

    side = max(cut.size)

    canvas = Image.new("RGB", (side, side), (128, 128, 128))

    canvas.paste(
        cut,
        ((side - cut.width) // 2, (side - cut.height) // 2),
        mask=cut.split()[-1]
    )

    return canvas.resize((SIZE, SIZE), Image.Resampling.LANCZOS)


def to_b64(img: Image.Image):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


# Initialize once
_session = new_session("u2net")

if not CHECKPOINT.exists():
    raise FileNotFoundError(f"Checkpoint not found: {CHECKPOINT}")

_model = Patchcore(
    backbone="wide_resnet50_2",
    layers=["layer2", "layer3"]
)

_engine = Engine(
    logger=False,
    enable_progress_bar=False
)


class AppleInspector:

    def predict(self, data: bytes):

        img = preprocess(Image.open(io.BytesIO(data)))

        if img is None:
            raise ValueError("No apple detected in the image")

        with tempfile.TemporaryDirectory() as tmp:

            path = Path(tmp) / "apple.png"
            img.save(path)

            predictions = _engine.predict(
                model=_model,
                dataset=PredictDataset(
                    path=path,
                    image_size=(SIZE, SIZE)
                ),
                ckpt_path=str(CHECKPOINT)
            )

        if not predictions:
            raise RuntimeError("PatchCore returned no predictions")

        prediction = predictions[0]

        score = getattr(prediction, "pred_score", None)
        amap = getattr(prediction, "anomaly_map", None)

        if score is None:
            score = prediction["pred_scores"]
            amap = prediction["anomaly_maps"]

        score = float(score.flatten()[0])

        if hasattr(amap, "cpu"):
            amap = amap.squeeze().cpu().numpy()
        else:
            amap = np.asarray(amap).squeeze()

        amap = np.clip(amap, 0, 1)

        heat = (
            colormaps["jet"](amap)[..., :3] * 255
        ).astype(np.uint8)

        overlay = (
            0.55 * np.asarray(img) +
            0.45 * heat
        ).astype(np.uint8)

        defective = score >= THRESHOLD

        borderline = (
            abs(score - THRESHOLD) <= MARGIN * THRESHOLD
        )

        return {
            "fruit": "apple",
            "prediction": "defective" if defective else "healthy",
            "is_defective": defective,
            "borderline": borderline,
            "anomaly_score": round(score, 4),
            "threshold": THRESHOLD,
            "processed_image": to_b64(img),
            "heatmap": to_b64(Image.fromarray(heat)),
            "overlay": to_b64(Image.fromarray(overlay))
        }
