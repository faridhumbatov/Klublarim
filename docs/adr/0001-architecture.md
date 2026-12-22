# ADR 0001: Modul Monolit Arxitekturası

- **Tarix:** 2026-05-01
- **Status:** Qəbul edilib

## Kontekst
Komandamız 3 tələbədən ibarətdir və semestr layihəsi üçün məhdud vaxtımız var. Layihədə 3 əsas sahə mövcuddur: klublar, tədbirlər və qeydiyyatlar (gözləmə siyahısı ilə).

## Qərar
Layihəni mikroservislərə bölmək əvəzinə **modul monolit** kimi qururuq. Bütün kod tək bir FastAPI tətbiqi içində işləyir, amma biznes sahələri `app/modules/` altında 3 ayrı qovluğa bölünür:
- `app/modules/clubs`
- `app/modules/events`
- `app/modules/registrations`

Hər modulun öz `models.py`, `schemas.py`, `service.py` və `router.py` faylları var.

## Niyə bu seçim?
- **Sadə quraşdırma:** Bir konteyner və bir baza ilə işləyir, şəbəkə gecikməsi və əlavə broker/API Gateway tələb etmir.
- **Komanda işinə uyğundur:** 3 nəfər bir-birinin koduna az mane olaraq öz modulunda işləyə bilir.
- **Asan izah və test:** Ləğv + gözləmə siyahısından keçid tək baza tranzaksiyası içində rahat və etibarlı işləyir.

## Mənfi tərəfləri / Trade-off
- Gələcəkdə yük çox artsa, modulları ayrı-ayrı miqyaslamaq üçün sonradan servislərə ayırmaq lazım gələ bilər. Universitet miqyasında bu problem deyil.
