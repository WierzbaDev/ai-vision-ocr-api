import os

from fastapi import Header, HTTPException, status

def verify_api_key(authorization: str = Header(...)):
    ESP32_API_KEY = os.environ.get("ESP32_API_KEY")

    if not ESP32_API_KEY:
        raise RuntimeError("ESP32_API_KEY not set in .env")

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authorization header",
        )

    token = authorization.removeprefix("Bearer ").strip()

    if token != ESP32_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authorization token",
        )

    return token