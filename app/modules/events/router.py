from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.clubs import service as clubs_service
from app.modules.events import service
from app.modules.events.schemas import EventCreate, EventOut
from app.modules.registrations import service as reg_service
from app.templates_config import templates

router = APIRouter()


@router.get("/events", response_class=HTMLResponse)
def events_page(
    request: Request,
    msg: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    events = service.list_events(db)
    clubs = clubs_service.list_clubs(db)

    event_rows = []
    for event in events:
        confirmed = sum(1 for r in event.registrations if r.status == "CONFIRMED")
        waitlisted = sum(1 for r in event.registrations if r.status == "WAITLISTED")
        event_rows.append(
            {
                "event": event,
                "confirmed": confirmed,
                "waitlisted": waitlisted,
                "is_full": confirmed >= event.capacity,
            }
        )

    return templates.TemplateResponse(
        request=request,
        name="events.html",
        context={"event_rows": event_rows, "clubs": clubs, "msg": msg, "error": error},
    )


@router.post("/events")
def create_event_form(
    club_id: int = Form(...),
    title: str = Form(...),
    event_date: str = Form(...),
    location: str = Form("Əsas korpus"),
    capacity: int = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    if len(title.strip()) < 2:
        err = quote("Tədbir adı ən azı 2 simvol olmalıdır.")
        return RedirectResponse(url=f"/events?error={err}", status_code=303)
    try:
        event = service.create_event(
            db,
            club_id=club_id,
            title=title,
            event_date=event_date,
            location=location,
            capacity=capacity,
            description=description,
        )
    except (service.ClubNotFoundError, ValueError) as exc:
        return RedirectResponse(url=f"/events?error={quote(str(exc))}", status_code=303)

    ok = quote(f"'{event.title}' tədbiri əlavə olundu.")
    return RedirectResponse(url=f"/events?msg={ok}", status_code=303)


@router.get("/events/{event_id}", response_class=HTMLResponse)
def event_detail_page(
    event_id: int,
    request: Request,
    msg: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    event = service.get_event(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Tədbir tapılmadı.")

    confirmed, waitlisted = reg_service.list_event_registrations(db, event_id)
    return templates.TemplateResponse(
        request=request,
        name="event_detail.html",
        context={
            "event": event,
            "confirmed": confirmed,
            "waitlisted": waitlisted,
            "is_full": len(confirmed) >= event.capacity,
            "msg": msg,
            "error": error,
        },
    )


@router.get("/api/events", response_model=list[EventOut])
def api_list_events(db: Session = Depends(get_db)):
    return service.list_events(db)


@router.post("/api/events", response_model=EventOut, status_code=201)
def api_create_event(payload: EventCreate, db: Session = Depends(get_db)):
    try:
        return service.create_event(
            db,
            club_id=payload.club_id,
            title=payload.title,
            event_date=payload.event_date,
            location=payload.location,
            capacity=payload.capacity,
            description=payload.description,
        )
    except service.ClubNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/api/events/{event_id}", response_model=EventOut)
def api_get_event(event_id: int, db: Session = Depends(get_db)):
    event = service.get_event(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Tədbir tapılmadı.")
    return event
