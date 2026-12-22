# ADR 0002: FastAPI, SQLite və Jinja2 Seçimi

- **Tarix:** 2026-05-01
- **Status:** Qəbul edilib

## Kontekst
Layihənin həm başa düşülən, həm də sürətli hazırlana bilən texnologiya yığınına ehtiyacı var. Komandanın əsas təcrübəsi Python üzrədir.

## Qərar
- **Backend:** Python + FastAPI
- **Baza və ORM:** SQLite + SQLAlchemy + Alembic
- **İnterfeys:** Jinja2 HTML şablonları (ayrıca SPA framework olmadan)

## Niyə bu seçim?
- **FastAPI:** Sadə sintaksis, Pydantic ilə hazır validasiya və `TestClient` ilə rahat test imkanı verir.
- **SQLite:** Ayrı verilənlər bazası serveri quraşdırmağa ehtiyac yoxdur, tək faylda işləyir, Docker və CI-da sürətlidir. SQLAlchemy və Alembic istifadə etdiyimiz üçün lazım olsa sonradan PostgreSQL-ə keçid asandır.
- **Jinja2:** React/Next.js əlavə etmədən bir layihədə həm API, həm sadə veb səhifələr verməyə imkan yaradır.

## Mənfi tərəfləri / Trade-off
- SQLite eyni anda çox yüksək yazma (concurrent write) yükü üçün nəzərdə tutulmayıb. Kiçik universitet portalı üçün tam kifayətdir.
