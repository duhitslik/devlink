from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.schemas.link import LinkCreate, LinkOut
from app.models.link import Link
from app.models.user import User
from app.services.db import get_db
from app.routers.auth import get_current_user
from app.services.ratelimit import global_limit
from app.utils.helpers import generate_alias

router = APIRouter(prefix="/links", tags=["links"])

@router.post("", response_model=LinkOut)
def create_link(payload: LinkCreate, 
                db: Session = Depends(get_db), 
                user: User = Depends(get_current_user),
                request: Request = None):
    if request:
        global_limit(request.client.host)
    alias = payload.alias or generate_alias()
    existing = db.query(Link).filter(Link.alias == alias).first()
    if existing:
        raise HTTPException(status_code=400, detail="Alias already exists")
    expires_at = None
    if payload.expires_in_days:
        expires_at = datetime.now(timezone.utc) + timedelta(days=payload.expires_in_days)
    link = Link(alias=alias, target_url=str(payload.target_url), created_by=user.id, expires_at=expires_at)
    db.add(link); db.commit(); db.refresh(link)
    return LinkOut(alias=link.alias, target_url=link.target_url, created_at=link.created_at, expires_at=link.expires_at, clicks=link.clicks)

@router.get("", response_model=list[LinkOut])
def my_links(db: Session = Depends(get_db), user: User = Depends(get_current_user), request: Request = None):
    if request:
        global_limit(request.client.host)
    links = db.query(Link).filter(Link.created_by == user.id).order_by(Link.created_at.desc()).all()
    return [LinkOut(alias=l.alias, target_url=l.target_url, created_at=l.created_at, expires_at=l.expires_at, clicks=l.clicks) for l in links]
