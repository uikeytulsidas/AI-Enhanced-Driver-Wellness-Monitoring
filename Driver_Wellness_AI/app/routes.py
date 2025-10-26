# app/routes.py
from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from pathlib import Path
import tempfile

# Import detection methods
from app.detection import analyze_video_file, analyze_image_bytes

router = APIRouter()

@router.get("/")
def root():
    return {"message": "Driver Wellness AI is running"}

@router.post("/analyze_video/")
async def analyze_video(file: UploadFile = File(...)):
    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp.flush()
        result = analyze_video_file(tmp.name)
    return JSONResponse(content=result)

@router.post("/analyze_frame/")
async def analyze_frame(file: UploadFile = File(...)):
    content = await file.read()
    result = analyze_image_bytes(content)
    return JSONResponse(content=result)
