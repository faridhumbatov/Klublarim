import logging

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.events.models import Event
from app.modules.registrations.models import STATUS_CONFIRMED, STATUS_WAITLISTED, Registration

logger = logging.getLogger("klublarim.registrations")


class EventNotFoundError(Exception):
    pass


class DuplicateRegistrationError(Exception):
    pass


class RegistrationNotFoundError(Exception):
    pass


def list_event_registrations(
    db: Session, event_id: int
) -> tuple[list[Registration], list[Registration]]:
    stmt = (
        select(Registration)
        .where(Registration.event_id == event_id)
        .order_by(Registration.created_at.asc(), Registration.id.asc())
    )
    rows = list(db.scalars(stmt).all())
    confirmed = [r for r in rows if r.status == STATUS_CONFIRMED]
    waitlisted = [r for r in rows if r.status == STATUS_WAITLISTED]
    return confirmed, waitlisted


def register_student(
    db: Session,
    event_id: int,
    student_name: str,
    student_email: str,
) -> Registration:
    event = db.get(Event, event_id)
    if not event:
        raise EventNotFoundError("Tədbir tapılmadı.")

    clean_name = student_name.strip()
    clean_email = student_email.strip().lower()

    if len(clean_name) < 2 or "@" not in clean_email:
        raise ValueError("Ad və düzgün e-poçt ünvanı daxil edilməlidir.")

    existing = db.scalar(
        select(Registration).where(
            Registration.event_id == event_id,
            Registration.student_email == clean_email,
        )
    )
    if existing:
        raise DuplicateRegistrationError("Bu tələbə artıq bu tədbirə qeydiyyatdan keçib.")

    confirmed_count = db.scalar(
        select(func.count(Registration.id)).where(
            Registration.event_id == event_id,
            Registration.status == STATUS_CONFIRMED,
        )
    )
    status = STATUS_CONFIRMED if (confirmed_count or 0) < event.capacity else STATUS_WAITLISTED

    registration = Registration(
        event_id=event_id,
        student_name=clean_name,
        student_email=clean_email,
        status=status,
    )
    db.add(registration)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateRegistrationError("Bu tələbə artıq bu tədbirə qeydiyyatdan keçib.") from exc

    db.refresh(registration)
    logger.info(
        "Qeydiyyat yaradıldı",
        extra={
            "extra_data": {
                "event_id": event_id,
                "registration_id": registration.id,
                "student_email": clean_email,
                "status": registration.status,
            }
        },
    )
    return registration


def cancel_registration(db: Session, registration_id: int) -> dict:
    registration = db.get(Registration, registration_id)
    if not registration:
        raise RegistrationNotFoundError("Qeydiyyat tapılmadı.")

    event_id = registration.event_id
    cancelled_student = registration.student_name
    was_confirmed = registration.status == STATUS_CONFIRMED

    db.delete(registration)
    db.flush()

    promoted = None
    if was_confirmed:
        next_in_line = db.scalar(
            select(Registration)
            .where(
                Registration.event_id == event_id,
                Registration.status == STATUS_WAITLISTED,
            )
            .order_by(Registration.created_at.asc(), Registration.id.asc())
            .limit(1)
        )
        if next_in_line:
            next_in_line.status = STATUS_CONFIRMED
            promoted = next_in_line

    db.commit()
    if promoted:
        db.refresh(promoted)

    logger.info(
        "Qeydiyyat ləğv edildi",
        extra={
            "extra_data": {
                "event_id": event_id,
                "cancelled_id": registration_id,
                "promoted_id": promoted.id if promoted else None,
            }
        },
    )
    return {
        "event_id": event_id,
        "cancelled_student": cancelled_student,
        "promoted_registration": promoted,
    }
