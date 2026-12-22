import logging

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.modules.clubs.models import Club
from app.modules.events.models import Event

logger = logging.getLogger("klublarim.events")


class ClubNotFoundError(Exception):
    pass


def list_events(db: Session) -> list[Event]:
    stmt = (
        select(Event)
        .options(joinedload(Event.club), joinedload(Event.registrations))
        .order_by(Event.event_date.asc(), Event.id.asc())
    )
    return list(db.scalars(stmt).unique().all())


def get_event(db: Session, event_id: int) -> Event | None:
    stmt = (
        select(Event)
        .options(joinedload(Event.club), joinedload(Event.registrations))
        .where(Event.id == event_id)
    )
    return db.scalars(stmt).unique().first()


def create_event(
    db: Session,
    club_id: int,
    title: str,
    event_date: str,
    capacity: int,
    location: str = "Əsas korpus",
    description: str = "",
) -> Event:
    club = db.get(Club, club_id)
    if not club:
        raise ClubNotFoundError("Seçilmiş klub tapılmadı.")

    if capacity < 1:
        raise ValueError("Yer limiti ən azı 1 olmalıdır.")

    event = Event(
        club_id=club_id,
        title=title.strip(),
        description=description.strip(),
        event_date=event_date.strip(),
        location=location.strip() or "Əsas korpus",
        capacity=capacity,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    logger.info(
        "Tədbir yaradıldı",
        extra={"extra_data": {"event_id": event.id, "club_id": club_id, "capacity": capacity}},
    )
    return event
