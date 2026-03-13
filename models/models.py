from pydantic import BaseModel, conint
from pydantic.fields import FieldInfo, Field
from sqlalchemy import Column, Text, Boolean, TIMESTAMP, func
from sqlalchemy.dialects.postgresql import UUID
import uuid

from typing_extensions import Annotated

from config.database import Base


class Job(Base):
    __tablename__ = "jobs"

    job_id = Column(UUID(as_uuid=True),
                    primary_key=True,
                    default=uuid.uuid4,
                    )
    status = Column(Text, nullable=False)

    image_path = Column(Text, nullable=False)

    result = Column(Text)
    ocr_text = Column(Text)
    error = Column(Text)

    sent_to_watch = Column(Boolean, nullable=False, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

class OCRResponse(BaseModel):
    text: str

class TokenConfigIn(BaseModel):
    value: Annotated[int, Field(gt=50, lt=4500)]