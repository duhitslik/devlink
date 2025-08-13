from datetime import date
from pydantic import BaseModel
from typing import List

class ClickSummary(BaseModel):
    alias: str
    total_clicks: int

class DailyClicks(BaseModel):
    date: date
    clicks: int

class DailyClicksOut(BaseModel):
    alias: str
    days: List[DailyClicks]
