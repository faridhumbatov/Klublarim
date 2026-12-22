from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RegistrationCreate(BaseModel):
    student_name: str = Field(..., min_length=2, max_length=120)
    student_email: str = Field(..., min_length=5, max_length=120)


class RegistrationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    student_name: str
    student_email: str
    status: str
    created_at: datetime


class CancelResponse(BaseModel):
    event_id: int
    cancelled_student: str
    promoted_registration: RegistrationOut | None = None
