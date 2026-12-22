import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.clubs.models import Club
from app.modules.events.models import Event
from app.modules.registrations.models import STATUS_CONFIRMED, STATUS_WAITLISTED, Registration

logger = logging.getLogger("klublarim.seed")


def seed_database(db: Session) -> None:
    club_count = db.scalar(select(func.count(Club.id)))
    if club_count and club_count > 0:
        return

    prog = Club(
        name="Proqramlaşdırma Klubu",
        description="Python, veb inkişaf və alqoritm dərsləri.",
    )
    debat = Club(
        name="Debat Klubu",
        description="Tənqidi düşüncə və natiqlik üzrə həftəlik məşqlər.",
    )
    robot = Club(
        name="Robototexnika Klubu",
        description="Arduino, sensorlar və mini elektronika layihələri.",
    )
    kitab = Club(
        name="Kitab Klubu",
        description="Aylıq kitab müzakirələri və ədəbiyyat görüşləri.",
    )
    db.add_all([prog, debat, robot, kitab])
    db.flush()

    ev_python = Event(
        club_id=prog.id,
        title="Python və FastAPI Workshop",
        description="Sadə REST API və SQLite ilə praktiki məşğələ.",
        event_date="2026-05-15 14:00",
        location="Korpus B, otaq 204",
        capacity=2,
    )
    ev_debat = Event(
        club_id=debat.id,
        title="Yaz Semestri Debat Turniri",
        description="Tələbə komandaları arasında dostluq yarışı.",
        event_date="2026-05-18 16:00",
        location="Akt zalı",
        capacity=20,
    )
    ev_robot = Event(
        club_id=robot.id,
        title="Arduino ilə İlk Layihə",
        description="Başlanğıc səviyyə üçün LED və sensor qoşulması.",
        event_date="2026-05-22 15:00",
        location="Laboratoriya 102",
        capacity=10,
    )
    ev_kitab = Event(
        club_id=kitab.id,
        title="Aylıq Kitab Müzakirəsi",
        description="Seçilmiş roman üzrə açıq fikir mübadiləsi.",
        event_date="2026-05-25 17:00",
        location="Kitabxana, oxu zalı",
        capacity=15,
    )
    db.add_all([ev_python, ev_debat, ev_robot, ev_kitab])
    db.flush()

    base_time = datetime(2026, 5, 1, 10, 0, tzinfo=timezone.utc)
    registrations = [
        Registration(
            event_id=ev_python.id,
            student_name="Fərid Həsənov",
            student_email="farid@uni.edu.az",
            status=STATUS_CONFIRMED,
            created_at=base_time,
        ),
        Registration(
            event_id=ev_python.id,
            student_name="Elvin Məmmədov",
            student_email="elvin@uni.edu.az",
            status=STATUS_CONFIRMED,
            created_at=base_time + timedelta(minutes=5),
        ),
        Registration(
            event_id=ev_python.id,
            student_name="Nərmin Əliyeva",
            student_email="narmin@uni.edu.az",
            status=STATUS_WAITLISTED,
            created_at=base_time + timedelta(minutes=10),
        ),
        Registration(
            event_id=ev_python.id,
            student_name="Murad Quliyev",
            student_email="murad@uni.edu.az",
            status=STATUS_WAITLISTED,
            created_at=base_time + timedelta(minutes=15),
        ),
        Registration(
            event_id=ev_debat.id,
            student_name="Rəsul Kərimov",
            student_email="resul@uni.edu.az",
            status=STATUS_CONFIRMED,
            created_at=base_time + timedelta(minutes=20),
        ),
        Registration(
            event_id=ev_debat.id,
            student_name="Aysel Babayeva",
            student_email="aysel@uni.edu.az",
            status=STATUS_CONFIRMED,
            created_at=base_time + timedelta(minutes=25),
        ),
        Registration(
            event_id=ev_robot.id,
            student_name="Hikmət Əliyev",
            student_email="hikmet@uni.edu.az",
            status=STATUS_CONFIRMED,
            created_at=base_time + timedelta(minutes=30),
        ),
    ]
    db.add_all(registrations)
    db.commit()
    logger.info("Başlanğıc seed məlumatları əlavə olundu")
