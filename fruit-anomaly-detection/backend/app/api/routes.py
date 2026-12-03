
from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.app.services.image_service import (
    save_uploaded_image,
    generate_heatmap
)

from backend.app.services.prediction_service import prediction_service
from backend.app.schemas.prediction import PredictionResponse


router = APIRouter(
    prefix="/api",
    tags=["Apple Inspection"]
)


@router.post(
    "/predict",
    response_model=PredictionResponse
)
async def predict_apple(file: UploadFile = File(...)):

    try:
        # Save uploaded image
        image_path = save_uploaded_image(file)

        # Run PatchCore
        result = prediction_service.predict(
            str(image_path)
        )

        # Generate anomaly heatmap and overlay
        visualizations = generate_heatmap(
            result["anomaly_map"],
            image_path
        )

        return PredictionResponse(
            fruit=result["fruit"],
            prediction=result["prediction"],
            is_defective=result["is_defective"],
            anomaly_score=result["anomaly_score"],
            image_filename=image_path.name,
            heatmap_url=(
                f"/outputs/{visualizations['heatmap_filename']}"
            ),
            overlay_url=(
                f"/outputs/{visualizations['overlay_filename']}"
            )
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )

    finally:
        await file.close()
