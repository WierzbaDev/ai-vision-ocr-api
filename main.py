import os
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, Request
from slowapi.errors import RateLimitExceeded
from starlette.responses import JSONResponse

from controller.image_controller import router
from core.rate_limit import limiter
app = FastAPI()
UPLOAD_DIR = "images"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def rate_limit_exception_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Too Many Requests"},
    )

app.include_router(router)