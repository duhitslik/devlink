from datetime import datetime
from pydantic import BaseModel, HttpUrl
from typing import Optional

class LinkCreate(BaseModel):
    target_url: HttpUrl
    alias: Optional[str] = None
    expires_in_days: Optional[int] = None

class LinkOut(BaseModel):
    alias: str
    target_url: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    clicks: int
