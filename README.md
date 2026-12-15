# Özel Ders Randevu Sistemi

Öğretmenlerle öğrencileri buluşturan basit bir web uygulaması. Öğretmenler branşlarını ve müsait saatlerini paylaşır, öğrenciler uygun öğretmeni bulup randevu alır.


## Özellikler

**Üyelik**
- Öğretmen veya öğrenci olarak kayıt olma
- Giriş ve çıkış yapma
- Role göre sayfa erişimi

**Öğretmen**
- Profil düzenleme (branş, saatlik ücret)
- Müsait saat ekleme
- Gelen randevuları onaylama veya reddetme

**Öğrenci**
- Öğretmenleri branşa göre arama ve listeleme
- Boş saatlere randevu alma
- Randevularını görme ve iptal etme

## İş Kuralları

| Kural | Açıklama |
|---|---|
| Tekil e-posta | Aynı e-posta ile ikinci kayıt yapılamaz. |
| Şifre uzunluğu | Şifre en az 6 karakter olmalıdır. |
| Rol yetkisi | Öğrenci öğretmen sayfalarına, öğretmen öğrenci sayfalarına erişemez. |
| Giriş zorunluluğu | Giriş yapmayan kullanıcı panellere erişemez. |
| Dolu saat | Aynı öğretmenin aynı saatine ikinci randevu alınamaz. |
| Geçmiş tarih | Geçmiş bir tarih veya saate randevu alınamaz. |
| İptal süresi | Randevu en geç 24 saat öncesine kadar iptal edilebilir. |

## Kullanılan Teknolojiler

- Python 3.10+
- Flask
- SQLite
- HTML ve CSS


## Kısa Kullanım

1. **Kayıt Ol** sayfasından öğretmen veya öğrenci olarak hesap oluşturun.
2. **Öğretmen:** Profilinizi doldurun ve müsait saatlerinizi ekleyin.
3. **Öğrenci:** Öğretmen listesinden branş seçin, boş bir saate randevu alın.
4. **Öğretmen:** Panelinizden gelen randevuyu onaylayın veya reddedin.
5. **Öğrenci:** "Randevularım" bölümünden randevunuzu takip edin, gerekirse iptal edin.



## Proje Yapısı

```
Ozel_Ders_Randevu_Sistemi/
├── app.py               # Uygulamanın giriş noktası
├── database.py          # Veritabanı tabloları ve bağlantı
├── auth.py              # Kayıt, giriş, çıkış
├── teacher.py           # Öğretmen işlemleri
├── student.py           # Öğrenci işlemleri
├── randevu.py           # Randevu iptali ve kuralları
├── requirements.txt
├── templates/           # HTML sayfaları
├── static/              # CSS dosyaları
├── KURULUM.md
├── KULLANIM.md
└── GEREKSINIMLER.md
```

## Ekip ve Görev Dağılımı

| Üye | Sorumluluk |
|---|---|
| Tuğba | Altyapı, veritabanı, ortak tasarım, kurulum kılavuzu |
| Sevim | Üyelik ve giriş sistemi, kullanım kılavuzu |
| Buse | Öğretmen paneli, randevu onay/red ve iptal kuralları |
| Neslihan | Öğrenci paneli, öğretmen arama, randevu alma, gereksinim listesi |
