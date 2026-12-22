from datetime import datetime, timedelta, timezone

from app.modules.clubs.models import Club
from app.modules.events.models import Event
from app.modules.registrations.models import STATUS_CONFIRMED, STATUS_WAITLISTED, Registration


def create_sample_event(db_session, capacity: int = 2) -> Event:
    club = Club(name="Test Klubu", description="Test")
    db_session.add(club)
    db_session.flush()

    event = Event(
        club_id=club.id,
        title="FastAPI Workshop",
        event_date="2026-06-01 14:00",
        location="Otaq 101",
        capacity=capacity,
    )
    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)
    return event


def test_register_within_capacity_is_confirmed(client, db_session):
    event = create_sample_event(db_session, capacity=2)

    res = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Fərid Həsənov", "student_email": "farid@uni.edu.az"},
    )
    assert res.status_code == 201
    assert res.json()["status"] == STATUS_CONFIRMED


def test_register_when_full_goes_to_waitlist(client, db_session):
    event = create_sample_event(db_session, capacity=2)

    r1 = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Tələbə 1", "student_email": "s1@uni.edu.az"},
    )
    r2 = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Tələbə 2", "student_email": "s2@uni.edu.az"},
    )
    r3 = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Tələbə 3", "student_email": "s3@uni.edu.az"},
    )

    assert r1.json()["status"] == STATUS_CONFIRMED
    assert r2.json()["status"] == STATUS_CONFIRMED
    assert r3.json()["status"] == STATUS_WAITLISTED


def test_cancel_confirmed_promotes_oldest_waitlisted(client, db_session):
    event = create_sample_event(db_session, capacity=1)
    t0 = datetime(2026, 5, 1, 10, 0, tzinfo=timezone.utc)

    confirmed = Registration(
        event_id=event.id,
        student_name="Elvin",
        student_email="elvin@uni.edu.az",
        status=STATUS_CONFIRMED,
        created_at=t0,
    )
    # Bilərəkdən əvvəl daha yeni, sonra daha köhnə vaxtla əlavə edirik ki,
    # created_at üzrə sıralamanın işlədiyini yoxlayaq.
    wait_newer = Registration(
        event_id=event.id,
        student_name="Murad",
        student_email="murad@uni.edu.az",
        status=STATUS_WAITLISTED,
        created_at=t0 + timedelta(minutes=20),
    )
    wait_older = Registration(
        event_id=event.id,
        student_name="Nərmin",
        student_email="narmin@uni.edu.az",
        status=STATUS_WAITLISTED,
        created_at=t0 + timedelta(minutes=5),
    )
    db_session.add_all([confirmed, wait_newer, wait_older])
    db_session.commit()

    cancel_res = client.delete(f"/api/registrations/{confirmed.id}")
    assert cancel_res.status_code == 200
    body = cancel_res.json()
    assert body["cancelled_student"] == "Elvin"
    assert body["promoted_registration"]["student_email"] == "narmin@uni.edu.az"
    assert body["promoted_registration"]["status"] == STATUS_CONFIRMED

    db_session.refresh(wait_older)
    db_session.refresh(wait_newer)
    assert wait_older.status == STATUS_CONFIRMED
    assert wait_newer.status == STATUS_WAITLISTED


def test_cancel_waitlisted_does_not_promote_anyone(client, db_session):
    event = create_sample_event(db_session, capacity=1)

    r1 = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Tələbə 1", "student_email": "s1@uni.edu.az"},
    ).json()
    r2 = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Tələbə 2", "student_email": "s2@uni.edu.az"},
    ).json()
    r3 = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Tələbə 3", "student_email": "s3@uni.edu.az"},
    ).json()

    assert r1["status"] == STATUS_CONFIRMED
    assert r2["status"] == STATUS_WAITLISTED
    assert r3["status"] == STATUS_WAITLISTED

    cancel_res = client.delete(f"/api/registrations/{r2['id']}")
    assert cancel_res.status_code == 200
    assert cancel_res.json()["promoted_registration"] is None

    regs = client.get(f"/api/events/{event.id}/registrations").json()
    statuses = {r["student_email"]: r["status"] for r in regs}
    assert statuses == {
        "s1@uni.edu.az": STATUS_CONFIRMED,
        "s3@uni.edu.az": STATUS_WAITLISTED,
    }


def test_duplicate_registration_blocked_case_insensitive(client, db_session):
    event = create_sample_event(db_session, capacity=5)

    first = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Rəsul", "student_email": "Resul@uni.edu.az"},
    )
    second = client.post(
        f"/api/events/{event.id}/registrations",
        json={"student_name": "Rəsul", "student_email": "resul@uni.edu.az"},
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_html_register_and_cancel_flow(client, db_session):
    event = create_sample_event(db_session, capacity=1)

    res1 = client.post(
        f"/events/{event.id}/register",
        data={"student_name": "Hikmət", "student_email": "hikmet@uni.edu.az"},
        follow_redirects=True,
    )
    assert res1.status_code == 200
    assert "CONFIRMED" in res1.text

    res2 = client.post(
        f"/events/{event.id}/register",
        data={"student_name": "Aysel", "student_email": "aysel@uni.edu.az"},
        follow_redirects=True,
    )
    assert res2.status_code == 200
    assert "WAITLISTED" in res2.text

    first_reg = (
        db_session.query(Registration)
        .filter(Registration.student_email == "hikmet@uni.edu.az")
        .first()
    )
    res_cancel = client.post(
        f"/registrations/{first_reg.id}/cancel",
        follow_redirects=True,
    )
    assert res_cancel.status_code == 200
    assert "Aysel" in res_cancel.text
    assert "avtomatik təsdiqləndi" in res_cancel.text
