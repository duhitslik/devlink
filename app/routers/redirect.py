from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.services.db import get_db
from app.models.link import Link, ClickEvent
from app.services.ratelimit import global_limit
from app.utils.helpers import get_client_ip

router = APIRouter(tags=["redirect"])

@router.get("/r/{alias}")
def redirect(alias: str, request: Request, db: Session = Depends(get_db)):
    global_limit(request.client.host)
    link = db.query(Link).filter(Link.alias == alias).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    if link.expires_at and link.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=410, detail="Link expired")
    # record click
    link.clicks = (link.clicks or 0) + 1
    ev = ClickEvent(
        link_id=link.id,
        ip=get_client_ip(request),
        referrer=request.headers.get("referer"),
        user_agent=request.headers.get("user-agent"),
    )
    db.add(ev)
    db.add(link)
    db.commit()
    return RedirectResponse(url=link.target_url, status_code=307)
