import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine, get_db
from app.logging_config import setup_logging
from app.modules.clubs.router import router as clubs_router
from app.modules.events.router import router as events_router
from app.modules.registrations.router import router as registrations_router
from app.seed import seed_database

setup_logging()
logger = logging.getLogger("klublarim.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.getenv("AUTO_SEED", "1") == "1":
        inspector = inspect(engine)
        if inspector.has_table("clubs"):
            db = SessionLocal()
            try:
                seed_database(db)
            finally:
                db.close()
    logger.info("Klublarim işə düşdü")
    yield


app = FastAPI(title="Klublarim", lifespan=lifespan)

static_dir = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

app.include_router(clubs_router)
app.include_router(events_router)
app.include_router(registrations_router)


@app.get("/")
def home():
    return RedirectResponse(url="/events", status_code=302)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "service": "klublarim", "database": "ok"}
    except Exception as exc:
        logger.error("Health yoxlaması uğursuz oldu", extra={"extra_data": {"error": str(exc)}})
        return JSONResponse(
            status_code=503,
            content={"status": "error", "service": "klublarim", "database": "unavailable"},
        )
