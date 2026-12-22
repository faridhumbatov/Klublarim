import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.clubs.models import Club

logger = logging.getLogger("klublarim.clubs")


class ClubAlreadyExistsError(Exception):
    pass


def list_clubs(db: Session) -> list[Club]:
    stmt = select(Club).order_by(Club.id.asc())
    return list(db.scalars(stmt).all())


def get_club(db: Session, club_id: int) -> Club | None:
    return db.get(Club, club_id)


def create_club(db: Session, name: str, description: str = "") -> Club:
    clean_name = name.strip()
    existing = db.scalar(select(Club).where(Club.name == clean_name))
    if existing:
        raise ClubAlreadyExistsError(f"'{clean_name}' adlı klub artıq mövcuddur.")

    club = Club(name=clean_name, description=description.strip())
    db.add(club)
    db.commit()
    db.refresh(club)

    logger.info("Klub yaradıldı", extra={"extra_data": {"club_id": club.id, "name": club.name}})
    return club
