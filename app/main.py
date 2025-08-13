from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.services.db import Base, engine
from app.models.user import User  # noqa
from app.models.link import Link, ClickEvent  # noqa
from app.routers import auth, links, analytics, redirect

app = FastAPI(title="DevLink - URL Shortener & Analytics")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables on startup
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(links.router)
app.include_router(analytics.router)
app.include_router(redirect.router)
