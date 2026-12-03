import warnings
warnings.filterwarnings("ignore")

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from anomalib.engine import Engine
from anomalib.models import Patchcore
from anomalib.data import PredictDataset

CKPT = r"results\patchcore_masked\apple\Patchcore\apple_masked\latest\weights\lightning\model.ckpt"
GOOD_DIR = "data_clean/apple/test/good"
DEFECT_DIR = "data_clean/apple/test/defect"

model = Patchcore(backbone="wide_resnet50_2", layers=["layer2", "layer3"])
engine = Engine()


def collect(folder):
    ds = PredictDataset(path=Path(folder), image_size=(256, 256))
    preds = engine.predict(model=model, dataset=ds, ckpt_path=CKPT)
    paths, scores = [], []
    for b in preds:
        s = getattr(b, "pred_score", None)
        p = getattr(b, "image_path", None)
        if s is None:                      # Anomalib 1.x returns dicts
            s, p = b["pred_scores"], b["image_path"]
        scores += [float(x) for x in s.flatten()]
        paths += [str(x) for x in p]
    return paths, scores


def sheet(paths, scores, title, out, n=12, cols=6, size=160):
    rows = (n + cols - 1) // cols
    img = Image.new("RGB", (cols * size, rows * size + 24), "white")
    ImageDraw.Draw(img).text((5, 5), title, fill="black")
    for k, (p, sc) in enumerate(zip(paths[:n], scores[:n])):
        t = Image.open(p).convert("RGB").resize((size, size))
        ImageDraw.Draw(t).text((4, 4), f"{sc:.2f}", fill="yellow")
        img.paste(t, ((k % cols) * size, 24 + (k // cols) * size))
    img.save(out)
    print("saved", out)


gp, gs = collect(GOOD_DIR)
dp, ds_ = collect(DEFECT_DIR)

order = np.argsort(gs)[::-1]   # good images with the HIGHEST scores = false positives
sheet([gp[i] for i in order], [gs[i] for i in order],
      "GOOD images scored as most anomalous", "results/false_positives.png")

order = np.argsort(ds_)        # defective images with the LOWEST scores = missed defects
sheet([dp[i] for i in order], [ds_[i] for i in order],
      "DEFECTIVE images scored as most normal", "results/missed_defects.png")