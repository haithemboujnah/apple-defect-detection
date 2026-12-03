
from pydantic import BaseModel


class PredictionResponse(BaseModel):

    fruit: str
    prediction: str
    is_defective: bool
    anomaly_score: float

    image_filename: str
    heatmap_url: str
    overlay_url: str
