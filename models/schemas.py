from pydantic import BaseModel
from uuid import UUID


class JobOut(BaseModel):
    job_id: UUID
    result: str

    class Config:
        orm_mode = True