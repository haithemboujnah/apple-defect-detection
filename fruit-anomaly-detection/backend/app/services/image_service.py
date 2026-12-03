
from pathlib import Path
from PIL import Image, ImageOps
import numpy as np
import uuid


ROOT = Path(__file__).resolve().parents[2]

UPLOAD_DIR = ROOT / "uploads"
OUTPUT_DIR = ROOT / "outputs"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def save_uploaded_image(upload_file):

    extension = Path(upload_file.filename).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png"]:
        raise ValueError(
            "Only JPG, JPEG and PNG images are supported."
        )

    image = Image.open(upload_file.file)
    image = ImageOps.exif_transpose(image).convert("RGB")

    filename = f"{uuid.uuid4().hex}.png"
    output_path = UPLOAD_DIR / filename

    image.save(output_path, format="PNG")

    return output_path


def generate_heatmap(anomaly_map, image_path):

    image_path = Path(image_path)

    # Load original image
    original = Image.open(image_path).convert("RGB")
    original = original.resize((256, 256))

    # Convert anomaly map to NumPy
    anomaly_map = np.asarray(anomaly_map, dtype=np.float32)
    anomaly_map = np.squeeze(anomaly_map)

    if anomaly_map.ndim != 2:
        raise ValueError(
            f"Expected a 2D anomaly map, got {anomaly_map.shape}"
        )

    # Handle invalid values
    anomaly_map = np.nan_to_num(
        anomaly_map,
        nan=0.0,
        posinf=0.0,
        neginf=0.0
    )

    # Normalize between 0 and 1
    min_value = float(anomaly_map.min())
    max_value = float(anomaly_map.max())

    if max_value > min_value:
        normalized = (
            (anomaly_map - min_value) /
            (max_value - min_value)
        )
    else:
        normalized = np.zeros_like(anomaly_map)

    # Resize anomaly map
    heat = Image.fromarray(
        (normalized * 255).astype(np.uint8)
    )

    heat = heat.resize(
        (256, 256),
        Image.Resampling.BILINEAR
    )

    values = np.asarray(heat, dtype=np.float32) / 255.0

    # Create a simple blue-to-red heatmap
    red = np.clip(2 * values, 0, 1)
    green = np.clip(2 * (1 - np.abs(values - 0.5) * 2), 0, 1)
    blue = np.clip(1 - 2 * values, 0, 1)

    colored = np.stack(
        [red, green, blue],
        axis=-1
    )

    heatmap_array = (colored * 255).astype(np.uint8)

    heatmap = Image.fromarray(heatmap_array)

    # Blend with original image
    overlay = Image.blend(
        original,
        heatmap,
        alpha=0.45
    )

    # Save generated images
    heatmap_filename = f"heatmap_{image_path.stem}.png"
    overlay_filename = f"overlay_{image_path.stem}.png"

    heatmap_path = OUTPUT_DIR / heatmap_filename
    overlay_path = OUTPUT_DIR / overlay_filename

    heatmap.save(heatmap_path)
    overlay.save(overlay_path)

    return {
        "heatmap_filename": heatmap_filename,
        "overlay_filename": overlay_filename
    }
