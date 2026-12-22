from app.modules.clubs.models import Club
from app.modules.events.models import Event
from app.seed import seed_database


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "ok"


def test_create_and_list_clubs(client):
    res = client.post(
        "/api/clubs",
        json={"name": "Şahmat Klubu", "description": "Həftəlik şahmat oyunları"},
    )
    assert res.status_code == 201
    club = res.json()
    assert club["name"] == "Şahmat Klubu"

    list_res = client.get("/api/clubs")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    page = client.get("/clubs")
    assert page.status_code == 200
    assert "Şahmat Klubu" in page.text


def test_duplicate_club_name_rejected(client):
    payload = {"name": "Debat Klubu", "description": "Debat məşqləri"}
    assert client.post("/api/clubs", json=payload).status_code == 201
    assert client.post("/api/clubs", json=payload).status_code == 409


def test_create_and_list_events(client):
    club = client.post("/api/clubs", json={"name": "IT Klubu", "description": ""}).json()

    event_res = client.post(
        "/api/events",
        json={
            "club_id": club["id"],
            "title": "Linux Seminarı",
            "event_date": "2026-06-10 15:00",
            "location": "Otaq 305",
            "capacity": 25,
            "description": "Başlanğıc seminar",
        },
    )
    assert event_res.status_code == 201
    event = event_res.json()
    assert event["capacity"] == 25

    page = client.get("/events")
    assert page.status_code == 200
    assert "Linux Seminarı" in page.text


def test_seed_database_is_idempotent(db_session):
    seed_database(db_session)
    seed_database(db_session)

    assert db_session.query(Club).count() == 4
    assert db_session.query(Event).count() == 4
