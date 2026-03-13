import shutil
import uuid

from fastapi import APIRouter, UploadFile, Request, File, HTTPException
from fastapi.params import Depends
from sqlalchemy.orm import Session

from config.auth import verify_api_key
from config.database import get_db
from models.models import Job, OCRResponse, TokenConfigIn
from service.analyze_service import analyze_job
from service.config_service import set_token_limit, get_token_limit
from service.openai_service import OpenAIService

from fastapi import BackgroundTasks
router = APIRouter(
    prefix="/api",
    tags=["api"]
)

openai_service = OpenAIService()

@router.get("/", dependencies=[Depends(verify_api_key)])
async def root(request: Request):
    return {"hello": "world"}

@router.post("/ocr-text", dependencies=[Depends(verify_api_key)])
async def ocr(request: Request, payload: OCRResponse):
    result = openai_service.solve_from_ocr_text_plain(payload.text)
    return {"result": result}

@router.post("/test-send")
async def test(request: Request, file: UploadFile = File(...)):
    if file.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(status_code=400, detail="Invalid file type")

    image_path = f"images/test.jpg"

    with open(image_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

@router.post("/upload-image", dependencies=[Depends(verify_api_key)])
async def upload_image_ovr(
        request: Request,
        background_tasks: BackgroundTasks,
        file: UploadFile = File(...),
        db: Session = Depends(get_db)
):
    if file.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(status_code=400, detail="Invalid file type")

    job_id = uuid.uuid4()
    image_path = f"images/{job_id}.jpg"

    with open(image_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    job = Job(
        job_id=job_id,
        status="processing",
        image_path=image_path,
        sent_to_watch=False
    )

    db.add(job)
    db.commit()

    background_tasks.add_task(analyze_job, job_id)

    return {
        "job_id": job_id,
    }

@router.get("/jobs")
def get_ready_jobs(db: Session = Depends(get_db)):
    return db.query(Job).filter(
        Job.status == "done",
        Job.sent_to_watch == False
    ).all()

@router.post("/jobs/{job_id}/ack")
def ack_job(job_id: uuid.UUID, db: Session = Depends(get_db)):
    job = db.query(Job).get(job_id)
    job.sent_to_watch = True
    db.commit()

@router.post("/config/ocr/max-output-tokens")
def configure_ocr_max_output(
        request: Request,
        payload: TokenConfigIn,
        db: Session = Depends(get_db),
):
    set_token_limit(db, "ocr_max_output_tokens", payload.value)
    return {
        "key": "ocr_max_output_tokens",
        "value": payload.value,
    }

@router.post("/config/analyse/max-output-tokens")
def configure_analyse_max_output(
        request: Request,
        payload: TokenConfigIn,
        db: Session = Depends(get_db),):
    set_token_limit(db, "analyse_max_output_tokens", payload.value)
    return {
        "key": "analyse_max_output_tokens",
        "value": payload.value,
    }

@router.get("/tokens")
def get_current_token_config(db: Session = Depends(get_db)):
    return {
        "ocr_max_output_tokens": get_token_limit(db, "ocr_max_output_tokens", 1000),
        "analyse_max_output_tokens": get_token_limit(db, "analyse_max_output_tokens", 600),
    }

