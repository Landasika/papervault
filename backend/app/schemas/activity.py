from datetime import datetime

from pydantic import BaseModel


class ActivityOut(BaseModel):
    id: int
    action: str
    paper_id: str | None = None
    detail: str | None = None
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True
