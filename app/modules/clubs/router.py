from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.modules.clubs import service
from app.modules.clubs.schemas import ClubCreate, ClubOut
from app.templates_config import templates

router = APIRouter()


@router.get("/clubs", response_class=HTMLResponse)
def clubs_page(
    request: Request,
    msg: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    clubs = service.list_clubs(db)
    return templates.TemplateResponse(
        request=request,
        name="clubs.html",
        context={"clubs": clubs, "msg": msg, "error": error},
    )


@router.post("/clubs")
def create_club_form(
    name: str = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    if len(name.strip()) < 2:
        err = quote("Klub adı ən azı 2 simvol olmalıdır.")
        return RedirectResponse(url=f"/clubs?error={err}", status_code=303)
    try:
        club = service.create_club(db, name=name, description=description)
    except service.ClubAlreadyExistsError as exc:
        return RedirectResponse(url=f"/clubs?error={quote(str(exc))}", status_code=303)

    ok = quote(f"'{club.name}' klubu əlavə olundu.")
    return RedirectResponse(url=f"/clubs?msg={ok}", status_code=303)


@router.get("/api/clubs", response_model=list[ClubOut])
def api_list_clubs(db: Session = Depends(get_db)):
    return service.list_clubs(db)


@router.post("/api/clubs", response_model=ClubOut, status_code=201)
def api_create_club(payload: ClubCreate, db: Session = Depends(get_db)):
    try:
        return service.create_club(db, name=payload.name, description=payload.description)
    except service.ClubAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
