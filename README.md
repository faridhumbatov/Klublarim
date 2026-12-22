# Klublarim — Tələbə Klubları üçün Tədbir Platforması

Klublarim universitet tələbə klublarının tədbirlərini elan etmək və tələbələrin qeydiyyatını idarə etmək üçün hazırlanmış sadə veb tətbiqidir.

## Komanda
- **Fərid** — Arxitektura (modul monolit), C4 diaqramı, ADR və klublar modulu
- **Rəsul** — Qeydiyyat və gözləmə siyahısı məntiqi, SQLite/Alembic miqrasiyası, `pytest` testləri
- **Hikmət** — HTML interfeys, Docker, `/health`, JSON loglama və GitHub Actions CI

## Əsas funksiyalar
- Klubların siyahısı və yeni klub əlavə etmək (`clubs`)
- Tədbirlərin siyahısı, yer limiti (`capacity`) və tarix (`events`)
- Tədbirə qeydiyyat və gözləmə siyahısı (`registrations`):
  - Boş yer varsa tələbə `CONFIRMED` statusu alır.
  - Yer doludursa tələbə `WAITLISTED` (gözləmə siyahısı) statusu alır.
  - Təsdiqlənmiş tələbə qeydiyyatını ləğv edəndə gözləmə siyahısındakı ilk tələbə (`created_at` üzrə ən köhnə) avtomatik `CONFIRMED` olur.
  - Eyni tələbə eyni tədbirə 2 dəfə yazıla bilmir.
- `/health` yoxlama endpoint-i və JSON formatında loglar.

## Docker ilə işə salmaq (1 komanda)

```bash
docker compose up --build
```

Tətbiq açıldıqdan sonra brauzerdə daxil olun:
- Tədbirlər: http://localhost:8000/events
- Klublar: http://localhost:8000/clubs
- Health: http://localhost:8000/health

Başlanğıcda bazaya 4 nümunə klub və 4 tədbir (biri dolu və gözləmə siyahısı ilə) avtomatik əlavə olunur.

## Lokal mühitdə işə salmaq

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload
```

## Testlər və kod yoxlaması

```bash
ruff check .
pytest --cov=app
```

## Sənədlər
- [Tələblər və ssenarilər](docs/requirements.md)
- [ADR 0001 — Arxitektura](docs/adr/0001-architecture.md)
- [ADR 0002 — Texnologiya seçimi](docs/adr/0002-tech-stack.md)
- [C4 Diaqramları](docs/diagrams/c4.md)
