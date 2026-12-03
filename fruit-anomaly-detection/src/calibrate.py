import json, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np
from sklearn.metrics import (roc_auc_score, roc_curve,
                             balanced_accuracy_score, confusion_matrix)
from anomalib.engine import Engine
from anomalib.models import Patchcore
from anomalib.data import PredictDataset

CKPT = r"results\patchcore_masked\apple\Patchcore\apple_masked\v0\weights\lightning\model.ckpt"
ROOT = Path("data_clean/apple")

model = Patchcore(backbone="wide_resnet50_2", layers=["layer2", "layer3"])
engine = Engine()

def collect(folder):
    ds = PredictDataset(path=Path(folder), image_size=(256, 256))
    preds = engine.predict(model=model, dataset=ds, ckpt_path=CKPT)
    out = []
    for b in preds:
        s = getattr(b, "pred_score", None)
        if s is None:
            s = b["pred_scores"]
        out += [float(x) for x in s.flatten()]
    return np.array(out)

vg, vb = collect(ROOT / "val/good"), collect(ROOT / "val/defect")
tg, tb = collect(ROOT / "test/good"), collect(ROOT / "test/defect")

# Threshold chosen on VALIDATION only
yv = np.r_[np.zeros(len(vg)), np.ones(len(vb))]
sv = np.r_[vg, vb]
fpr, tpr, thr = roc_curve(yv, sv)
t_youden = float(thr[np.argmax(tpr - fpr)])
t_p95 = float(np.percentile(vg, 95))   # caps false positives near 5%

# Evaluation on TEST
yt = np.r_[np.zeros(len(tg)), np.ones(len(tb))]
st = np.r_[tg, tb]
print(f"Test AUROC = {roc_auc_score(yt, st):.3f}")
for name, t in [("youden", t_youden), ("p95_good", t_p95)]:
    pred = st >= t
    tn, fp, fn, tp = confusion_matrix(yt, pred).ravel()
    print(f"[{name}] thr={t:.3f}  balanced_acc={balanced_accuracy_score(yt, pred):.3f}  "
          f"TPR={tp/(tp+fn):.3f}  FPR={fp/(fp+tn):.3f}  (TN={tn} FP={fp} FN={fn} TP={tp})")

json.dump({"threshold": t_youden, "threshold_strict": t_p95,
           "borderline_margin": 0.10, "checkpoint": CKPT},
          open("threshold.json", "w"), indent=2)
print("saved threshold.json")