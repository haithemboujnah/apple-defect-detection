import warnings
warnings.filterwarnings("ignore")

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, roc_curve, f1_score

from anomalib.engine import Engine
from anomalib.models import Patchcore
from anomalib.data import PredictDataset

# ---- ADAPT THESE PATHS ----
CKPT = r"results\patchcore_masked\apple\Patchcore\apple_masked\latest\weights\lightning\model.ckpt"
GOOD_DIR = "data_clean/apple/test/good"
DEFECT_ROOT = "data_clean/apple/test"   # every subfolder except "good" counts as defective
# ---------------------------

assert Path(CKPT).exists(), f"Checkpoint not found: {CKPT}"
assert Path(GOOD_DIR).exists(), f"Folder not found: {GOOD_DIR}"

model = Patchcore(backbone="wide_resnet50_2", layers=["layer2", "layer3"])
engine = Engine()


def collect(folder):
    ds = PredictDataset(path=Path(folder), image_size=(256, 256))
    preds = engine.predict(model=model, dataset=ds, ckpt_path=CKPT)
    scores = []
    for batch in preds:
        s = getattr(batch, "pred_score", None)
        if s is None:
            s = batch["pred_scores"]
        scores += [float(x) for x in s.flatten()]
    return scores


good = np.array(collect(GOOD_DIR))

bad_scores = []
for d in sorted(Path(DEFECT_ROOT).iterdir()):
    if d.is_dir() and d.name != "good":
        print(f"Scoring defect folder: {d.name}")
        bad_scores += collect(d)
bad = np.array(bad_scores)

y = np.r_[np.zeros(len(good)), np.ones(len(bad))]
s = np.r_[good, bad]

print("\n=== RESULTS ===")
print(f"good images: {len(good)}, defective images: {len(bad)}")
print(f"AUROC = {roc_auc_score(y, s):.3f}")
print(f"good: mean={good.mean():.3f}  p95={np.percentile(good, 95):.3f}")
print(f"bad : mean={bad.mean():.3f}  p5={np.percentile(bad, 5):.3f}")

fpr, tpr, thr = roc_curve(y, s)
best = thr[np.argmax(tpr - fpr)]
print(f"best threshold = {best:.3f}")
print(f"F1 at best threshold = {f1_score(y, s >= best):.3f}")

Path("results").mkdir(exist_ok=True)
plt.hist(good, bins=30, alpha=.6, label="good")
plt.hist(bad, bins=30, alpha=.6, label="defective")
plt.axvline(best, color="k", ls="--", label="threshold")
plt.legend()
plt.xlabel("anomaly score")
plt.savefig("results/score_hist.png", dpi=150)
print("Histogram saved: results/score_hist.png")