
from pathlib import Path
from threading import Lock

import torch
from anomalib.data import PredictDataset
from anomalib.engine import Engine
from anomalib.models import Patchcore


ROOT = Path(__file__).resolve().parents[3]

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


class ApplePredictionService:

    def __init__(self):
        self.model = Patchcore()
        self.engine = Engine(
            accelerator="auto",
            devices=1
        )
        self.lock = Lock()

        if not CHECKPOINT.exists():
            raise FileNotFoundError(
                f"Checkpoint not found: {CHECKPOINT}"
            )

        print("Apple PatchCore service initialized.")
        print("Checkpoint:", CHECKPOINT)

    def predict(self, image_path: str):

        image = Path(image_path)

        if not image.exists():
            raise FileNotFoundError(
                f"Image not found: {image}"
            )

        dataset = PredictDataset(
            path=str(image),
            image_size=(256, 256)
        )

        with self.lock:
            predictions = self.engine.predict(
                model=self.model,
                dataset=dataset,
                ckpt_path=str(CHECKPOINT)
            )

        if not predictions:
            raise RuntimeError("No predictions returned.")

        prediction = predictions[0]

        label = bool(
            prediction.pred_label.detach().cpu().item()
        )

        score = float(
            prediction.pred_score.detach().cpu().item()
        )

        anomaly_map = (
            prediction.anomaly_map
            .detach()
            .cpu()
            .squeeze()
            .numpy()
        )

        return {
            "fruit": "apple",
            "prediction": "defective" if label else "healthy",
            "is_defective": label,
            "anomaly_score": score,
            "anomaly_map": anomaly_map
        }


prediction_service = ApplePredictionService()
