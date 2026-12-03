
from fastapi import FastAPI, UploadFile, File, HTTPException
from backend.app.inference import AppleInspector

app = FastAPI(
    title="Apple Inspector API",
    description="Apple defect detection using PatchCore",
    version="1.0.0"
)

inspector = AppleInspector()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    print("FILE RECEIVED:", file.filename)
    print("CONTENT TYPE:", file.content_type)

    data = await file.read()
    print("FILE SIZE:", len(data), "bytes")

    try:
        return inspector.predict(data)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
