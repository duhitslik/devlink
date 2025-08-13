from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.schemas.analytics import ClickSummary, DailyClicks, DailyClicksOut
from app.models.link import Link, ClickEvent
from app.models.user import User
from app.services.db import get_db
from app.routers.auth import get_current_user
from app.services.ratelimit import global_limit

router = APIRouter(prefix="/analytics", tags=["analytics"])

def get_link_owned(alias: str, user: User, db: Session) -> Link:
    link = db.query(Link).filter(Link.alias == alias).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    if link.created_by != user.id:
        raise HTTPException(status_code=403, detail="Not owner")
    return link

@router.get("/{alias}/summary", response_model=ClickSummary)
def summary(alias: str, db: Session = Depends(get_db), user: User = Depends(get_current_user), request: Request = None):
    if request:
        global_limit(request.client.host)
    link = get_link_owned(alias, user, db)
    return ClickSummary(alias=alias, total_clicks=link.clicks or 0)

@router.get("/{alias}/daily", response_model=DailyClicksOut)
def daily(alias: str, db: Session = Depends(get_db), user: User = Depends(get_current_user), request: Request = None):
    if request:
        global_limit(request.client.host)
    link = get_link_owned(alias, user, db)
    rows = (
        db.query(func.date(ClickEvent.ts).label("day"), func.count(ClickEvent.id))
        .filter(ClickEvent.link_id == link.id)
        .group_by(func.date(ClickEvent.ts))
        .order_by(func.date(ClickEvent.ts))
        .all()
    )
    days = [DailyClicks(date=r[0], clicks=r[1]) for r in rows]
    return DailyClicksOut(alias=alias, days=days)
