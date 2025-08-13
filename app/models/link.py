from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func, Text
from sqlalchemy.orm import relationship
from app.services.db import Base

class Link(Base):
    __tablename__ = "links"
    id = Column(Integer, primary_key=True, index=True)
    alias = Column(String(32), unique=True, index=True, nullable=False)
    target_url = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    clicks = Column(Integer, default=0)

    owner = relationship("User")

class ClickEvent(Base):
    __tablename__ = "click_events"
    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey("links.id"), index=True, nullable=False)
    ts = Column(DateTime(timezone=True), server_default=func.now())
    ip = Column(String(64))
    referrer = Column(String(512))
    user_agent = Column(String(512))
