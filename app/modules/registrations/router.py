from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.registrations import service
from app.modules.registrations.models import STATUS_CONFIRMED
from app.modules.registrations.schemas import CancelResponse, RegistrationCreate, RegistrationOut

router = APIRouter()


@router.post("/events/{event_id}/register")
def register_form(
    event_id: int,
    student_name: str = Form(...),
    student_email: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        reg = service.register_student(
            db,
            event_id=event_id,
            student_name=student_name,
            student_email=student_email,
        )
    except service.EventNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (service.DuplicateRegistrationError, ValueError) as exc:
        return RedirectResponse(url=f"/events/{event_id}?error={quote(str(exc))}", status_code=303)

    if reg.status == STATUS_CONFIRMED:
        msg = f"{reg.student_name} tədbirə təsdiqləndi (CONFIRMED)."
    else:
        msg = f"Yer doludur. {reg.student_name} gözləmə siyahısına əlavə olundu (WAITLISTED)."
    return RedirectResponse(url=f"/events/{event_id}?msg={quote(msg)}", status_code=303)


@router.post("/registrations/{registration_id}/cancel")
def cancel_form(registration_id: int, db: Session = Depends(get_db)):
    try:
        result = service.cancel_registration(db, registration_id)
    except service.RegistrationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    promoted = result["promoted_registration"]
    if promoted:
        msg = (
            f"{result['cancelled_student']} qeydiyyatı ləğv etdi. "
            f"{promoted.student_name} gözləmə siyahısından avtomatik təsdiqləndi (CONFIRMED)."
        )
    else:
        msg = f"{result['cancelled_student']} qeydiyyatı ləğv etdi."
    return RedirectResponse(url=f"/events/{result['event_id']}?msg={quote(msg)}", status_code=303)


@router.get("/api/events/{event_id}/registrations", response_model=list[RegistrationOut])
def api_list_registrations(event_id: int, db: Session = Depends(get_db)):
    confirmed, waitlisted = service.list_event_registrations(db, event_id)
    return confirmed + waitlisted


@router.post(
    "/api/events/{event_id}/registrations",
    response_model=RegistrationOut,
    status_code=201,
)
def api_register_student(
    event_id: int,
    payload: RegistrationCreate,
    db: Session = Depends(get_db),
):
    try:
        return service.register_student(
            db,
            event_id=event_id,
            student_name=payload.student_name,
            student_email=payload.student_email,
        )
    except service.EventNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.DuplicateRegistrationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/api/registrations/{registration_id}", response_model=CancelResponse)
def api_cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    try:
        return service.cancel_registration(db, registration_id)
    except service.RegistrationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
