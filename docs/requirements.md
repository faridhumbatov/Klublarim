# Tələblər (Requirements)

## User Story-lər

1. **Klubları görmək:** Tələbə kimi universitetdə olan klubların siyahısını görmək istəyirəm ki, marağıma uyğun klub seçə bilim.
2. **Yeni klub əlavə etmək:** Klub rəhbəri kimi yeni klub yarada bilmək istəyirəm ki, tədbirlərimizi həmin klubun adı altında paylaşaq.
3. **Tədbirləri izləmək:** Tələbə kimi qarşıdan gələn tədbirləri, tarixini və neçə boş yer qaldığını görmək istəyirəm.
4. **Tədbir yaratmaq:** Klub rəhbəri kimi yer limiti (`capacity`) və tarix göstərərək yeni tədbir əlavə etmək istəyirəm.
5. **Tədbirə qeydiyyat:** Tələbə kimi adımı və universitet e-poçtumu yazaraq tədbirə qeydiyyatdan keçmək istəyirəm.
6. **Gözləmə siyahısı:** Tələbə kimi yer dolsa belə gözləmə siyahısına düşmək istəyirəm ki, kimsə ləğv edəndə növbəm çatsın.
7. **Qeydiyyatı ləğv etmək:** Tələbə kimi iştirak edə bilməyəndə qeydiyyatımı ləğv etmək istəyirəm ki, yerim boş qalmasın və növbəti tələbəyə keçsin.

---

## Çətin hissə: Qeydiyyat və Gözləmə Siyahısı (Given–When–Then)

### Ssenari 1: Boş yer olduqda qeydiyyat
- **Given:** "Python Workshop" tədbirinin yer limiti `2`-dir və hazırda `1` təsdiqlənmiş tələbə var.
- **When:** Yeni tələbə (`elvin@uni.edu.az`) qeydiyyatdan keçir.
- **Then:** Qeydiyyat `CONFIRMED` statusu ilə yadda saxlanır.

### Ssenari 2: Yer dolduqda gözləmə siyahısına düşmək
- **Given:** "Python Workshop" tədbirinin yer limiti `2`-dir və artıq `2` tələbə `CONFIRMED` statusundadır.
- **When:** Yeni tələbə (`narmin@uni.edu.az`) qeydiyyatdan keçir.
- **Then:** Qeydiyyat `WAITLISTED` statusu ilə gözləmə siyahısına əlavə olunur.

### Ssenari 3: Ləğv zamanı gözləmə siyahısından avtomatik keçid
- **Given:** Tədbirdə `2` nəfər `CONFIRMED`, gözləmə siyahısında isə əvvəl `Nərmin`, sonra `Murad` (`WAITLISTED`) var.
- **When:** Təsdiqlənmiş iştirakçılardan biri qeydiyyatını ləğv edir.
- **Then:** `created_at` vaxtına görə ən köhnə gözləyən tələbə (`Nərmin`) avtomatik `CONFIRMED` olur, `Murad` isə `WAITLISTED` qalır.

### Ssenari 4: Eyni tələbənin iki dəfə qeydiyyatının qarşısının alınması
- **Given:** `farid@uni.edu.az` artıq "Python Workshop" tədbirinə yazılıb.
- **When:** Eyni e-poçt ünvanı ilə həmin tədbirə yenidən qeydiyyat göndərilir.
- **Then:** Sistem dublikat qeydiyyata icazə vermir və xəta mesajı qaytarır.
