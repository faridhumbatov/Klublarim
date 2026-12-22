# Klublarim — Müdafiə üçün Danışıq Mətni

Komanda üzvləri: **Fərid**, **Rəsul**, **Hikmət**  
Təxmini çıxış müddəti: 6–8 dəqiqə (hər üzv 2–2.5 dəqiqə)

---

## Fərid (Slayd 1–3)

### Slayd 1 — Başlıq
Salam. Bizim semestr layihəmizin adı **Klublarim** — universitet tələbə klubları üçün sadə tədbir və qeydiyyat platformasıdır. Komandamız 3 nəfərdən ibarətdir: mən Fərid, Rəsul və Hikmət. Mən arxitektura və texniki qərarlar barədə danışacağam, Rəsul gözləmə siyahısı məntiqi və testləri izah edəcək, Hikmət isə işlək demonu, Docker və CI/CD hissəsini göstərəcək.

### Slayd 2 — Layihənin Məqsədi və Arxitektura
Universitetdə klublar tədbir elan edəndə adətən WhatsApp və ya Telegram qruplarında paylaşılır. Nəticədə neçə nəfərin yazıldığı, yerin dolub-dolmadığı və kimsə gəlməyəndə yerin kimə qaldığı qarışır.

Klublarim bunu sadə bir veb portalda həll edir. Arxitektura olaraq **modul monolit** seçmişik. Tətbiq tək bir FastAPI proyektidir, amma `app/modules/` qovluğu altında 3 müstəqil moduldan ibarətdir:
1. `clubs` — klubların siyahısı və əlavə edilməsi;
2. `events` — tədbirlər, tarix və yer limiti (`capacity`);
3. `registrations` — layihənin əsas və çətin hissəsi olan qeydiyyat və gözləmə siyahısı.

Hər modulun öz modeli, sxeması, servis məntiqi və router-i ayrı fayldadır, ona görə kod qarışmır.

### Slayd 3 — C4 Diaqramı və ADR Qərarları
Burada sistemin sadə C4 konteyner görünüşünü görürsünüz: tələbələr və klub rəhbərləri brauzerdən HTTP ilə FastAPI tətbiqinə qoşulur, tətbiq isə məlumatları SQLite bazasında saxlayır.

Əsas qərarlarımızı `docs/adr/` qovluğunda qeyd etmişik:
- **ADR 0001:** Niyə mikroservis yox, modul monolit? 3 nəfərlik tələbə komandası üçün mikroservis lazımsız şəbəkə və quraşdırma çətinliyi yaradardı. Modul monolitdə isə həm kod səliqəli bölünür, həm də qeydiyyat ləğvi zamanı avtomatik keçid tək baza tranzaksiyası içində təhlükəsiz işləyir.
- **ADR 0002:** Niyə FastAPI, SQLite və Jinja2? Python-u hamımız yaxşı bilirik. SQLite ayrıca baza serveri istəmir, Docker və testlərdə çox sürətlidir. Jinja2 sayəsində ayrıca React yazmadan tək layihədə sadə veb səhifələr əldə etdik.

İndi sözü Rəsula verirəm.

---

## Rəsul (Slayd 4–6)

### Slayd 4 — Çətin Hissə: Gözləmə Siyahısı Məntiqi
Salam. Mən layihənin əsas biznes məntiqindən — qeydiyyat və gözləmə siyahısından danışacağam.

Burada 4 əsas qaydamız var:
1. Eyni tələbə eyni tədbirə iki dəfə yazıla bilməz — bunu e-poçt ünvanını kiçik hərflərə çevirib yoxlayırıq.
2. Tədbirdə `CONFIRMED` iştirakçıların sayı `capacity`-dən azdırsa, yeni tələbə `CONFIRMED` olur.
3. Yer dolubsa, tələbə `WAITLISTED` statusu ilə gözləmə siyahısına düşür. Sağdakı şəkildə `Python və FastAPI Workshop` tədbiri 2/2 doludur, Nərmin 1-ci, Murad isə 2-ci növbədədir.
4. Ən vacib hissə: `CONFIRMED` olan kimsə qeydiyyatını ləğv edəndə, sistem həmin tədbirin `WAITLISTED` siyahısından `created_at` vaxtına görə ən köhnə tələbəni tapır və avtomatik `CONFIRMED` edir. Əgər gözləmə siyahısındakı biri ləğv edirsə, sadəcə siyahıdan çıxır və başqa heç kim dəyişmir.

### Slayd 5 — Verilənlər Bazası və Alembic Miqrasiyası
Verilənlər bazasında 3 sadə cədvəl var: `clubs`, `events` və `registrations`.

Dublikat qeydiyyatı təkcə Python kodunda yox, baza səviyyəsində də qoruyuruq — `registrations` cədvəlində `(event_id, student_email)` üzərində `UNIQUE` məhdudiyyəti var.

Cədvəlləri kod içində əl ilə yaratmaq əvəzinə **Alembic** miqrasiyası istifadə edirik (`0001_initial_tables.py`). Tətbiq Docker-də qalxanda əvvəl `alembic upgrade head` işləyir, sonra isə baza boşdursa başlanğıc seed məlumatları — 4 klub və 4 tədbir avtomatik əlavə olunur.

### Slayd 6 — Avtomatlaşdırılmış Testlər (`pytest`)
Məntiqin düzgün işlədiyinə əmin olmaq üçün `tests/` qovluğunda `pytest` ilə 11 test yazmışıq. Hər test təmiz in-memory SQLite bazasında işləyir, yəni bir-birinə təsir etmir.

Xüsusilə bunları yoxlamışıq:
- yer olduqda `CONFIRMED`, dolduqda `WAITLISTED` verilməsi;
- ləğv zamanı məhz `created_at` üzrə ən köhnə tələbənin təsdiqlənməsi;
- gözləmədə olanın ləğvində artıq keçid olmaması;
- eyni e-poçtla (böyük/kiçik hərf fərqi olsa belə) təkrar qeydiyyatın bloklanması;
- həm JSON API, həm HTML form axını və `/health` endpoint-i.

`ruff check .` xətasız keçir, `pytest --cov=app` isə 11/11 yaşıl və ümumi 86% örtük (qeydiyyat servisində 90%) göstərir. Sözü Hikmətə verirəm.

---

## Hikmət (Slayd 7–9)

### Slayd 7 — İşlək Demo: Klublar və Tədbirlər
Salam. Mən saytın real işlək görünüşünü və infrastruktur tərəfini göstərəcəyəm.

İnterfeysi qəsdən maksimum sadə, ağ fonda və sakit universitet portalı üslubunda hazırlamışıq. Solda `/clubs` səhifəsidir — mövcud 4 klub cədvəldə görünür və aşağıdakı formadan yeni klub əlavə etmək olur. Sağda `/events` səhifəsidir — hər tədbirin klubu, tarixi, doluluq nisbəti (məsələn `2 / 2`) və gözləmə siyahısındakı tələbə sayı aydın göstərilir.

### Slayd 8 — İşlək Demo: Ləğv və Avtomatik Keçid
Burada çətin hissənin canlı nəticəsini görürsünüz. `Python və FastAPI Workshop` tədbiri 2/2 dolu idi və Elvin Məmmədov təsdiqlənmiş siyahıda idi. Elvin "Ləğv et" düyməsini sıxan kimi:
- yuxarıda yaşıl bildiriş çıxır ki, Elvin ləğv etdi və Nərmin Əliyeva avtomatik `CONFIRMED` oldu;
- Nərmin yuxarıdakı təsdiqlənmiş cədvələ keçir;
- Murad isə gözləmə siyahısında 1-ci növbəyə qalxır.

### Slayd 9 — Docker, GitHub Actions və `/health`
Layihəni istənilən kompüterdə işə salmaq üçün tək komanda kifayətdir: `docker compose up --build`. Dockerfile içində təhlükəsizlik üçün `appuser` (non-root istifadəçi) və `HEALTHCHECK` əlavə etmişik.

Keyfiyyət və təhlükəsizlik üçün GitHub Actions CI pipeline qurmuşuq: hər push və PR-da avtomatik olaraq `ruff` lint, `pytest` + coverage, `Semgrep` statik kod təhlükəsizliyi skanı, `docker build` və `Trivy` ilə image zəiflik yoxlaması işləyir.

Həmçinin `logging` modulu ilə logları JSON formatında çıxarırıq və `/health` endpoint-i bazaya `SELECT 1` göndərərək həm tətbiqin, həm bazanın sağlam olduğunu təsdiqləyir.

Diqqətiniz üçün təşəkkür edirik. Suallarınız varsa cavablandırmağa hazırıq.

---

## Müəllimin Verə Biləcəyi Suallar və Qısa Cavablar

### 1. Niyə mikroservis yox, modul monolit seçdiniz?
**Cavab (Fərid):** 3 nəfərlik semestr layihəsi üçün mikroservis əlavə şəbəkə, mesaj növbəsi və deploy çətinliyi gətirərdi. Modul monolitdə kod `clubs`, `events`, `registrations` modullarına səliqəli bölünür, amma tək baza tranzaksiyası işlədə bildiyimiz üçün ləğv + avtomatik keçid məntiqi daha sadə və etibarlı olur.

### 2. İki tələbə eyni anda son boş yerə və ya eyni e-poçtla yazılsa nə baş verir?
**Cavab (Rəsul):** Eyni e-poçt üçün həm Python kodunda yoxlama var, həm də SQLite cədvəlində `UNIQUE(event_id, student_email)` məhdudiyyəti qoymuşuq — ona görə baza səviyyəsində dublikat mümkün deyil və `IntegrityError` tutulub istifadəçiyə xəta qaytarılır. Çox yüksək paralel yük olarsa, gələcəkdə PostgreSQL-ə keçib `SELECT ... FOR UPDATE` ilə sətir kilidləməsi əlavə etmək olar.

### 3. Gözləmə siyahısında kimin birinci keçəcəyi necə müəyyən olunur?
**Cavab (Rəsul):** `registrations/service.py` faylında `cancel_registration` funksiyası əvvəlcə ləğv edilən qeydiyyatın `CONFIRMED` olub-olmadığını yoxlayır. Əgər `CONFIRMED` idisə, həmin tədbirin `WAITLISTED` yazıları içindən `ORDER BY created_at ASC, id ASC LIMIT 1` sorğusu ilə ən köhnə yazını tapıb `CONFIRMED` edir və hamısını bir `db.commit()` içində saxlayır.

### 4. Sabah SQLite yerinə PostgreSQL-ə keçmək lazım olsa, çox kod dəyişməlidirmi?
**Cavab (Rəsul):** Xeyr. Biz SQLAlchemy ORM və Alembic istifadə etmişik, bağlantı ünvanı isə `DATABASE_URL` mühit dəyişənindən oxunur. Yalnız `DATABASE_URL` dəyişib PostgreSQL sürücüsü (`psycopg`) əlavə etmək kifayətdir.

### 5. `/health` endpoint-i və JSON loglama nə üçün lazımdır?
**Cavab (Hikmət):** `/health` sadəcə "server açıqdır" demir, bazaya `SELECT 1` göndərib SQLite bağlantısını da yoxlayır; Docker `HEALTHCHECK` də bunu istifadə edir. JSON loglama isə loqların həm insan, həm də monitorinq alətləri (məsələn Loki, ELK) tərəfindən asan oxunması və filtrlənməsi üçündür.

### 6. GitHub Actions-da Semgrep və Trivy nəyi yoxlayır?
**Cavab (Hikmət):** **Semgrep** bizim yazdığımız Python kodunu statik analiz edib təhlükəsizlik boşluqlarını (məsələn SQL injection, təhlükəli funksiyalar) axtarır. **Trivy** isə qurulan Docker image-inin içindəki əməliyyat sistemi paketlərində və Python kitabxanalarında məlum `HIGH` və `CRITICAL` zəifliklərin (CVE) olub-olmadığını yoxlayır.
