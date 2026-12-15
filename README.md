# Özel Ders Randevu Sistemi

Öğretmenler ve öğrenciler için web tabanlı bir özel ders randevu uygulaması. Öğretmenler müsait saatlerini ekler ve gelen istekleri yanıtlar; öğrenciler branşa göre öğretmen arar ve boş bir saate randevu alır.


## Özellikler

**Öğretmen**
- Branş ve saatlik ücret bilgilerini içeren profil
- Müsait saat ekleme (08:00–21:00 arası, saat başı)
- Gelen randevu isteklerini onaylama ya da reddetme

**Öğrenci**
- Öğretmenleri branşa göre arama (büyük/küçük harf ve Türkçe i/İ farkı gözetilmez)
- Öğretmenin boş saatlerini görme ve randevu alma
- "Randevularım" sayfasında randevuları ve durumlarını izleme
- Derse 24 saat veya daha fazla varken randevu iptal etme

**Ortak**
- Öğretmen ya da öğrenci rolüyle kayıt, giriş ve çıkış
- Her rol yalnızca kendi sayfalarına girebilir

## Temel kurallar

- Aynı e-postayla ikinci kayıt yapılamaz; şifre en az 6 karakterdir.
- Dolu bir saate ikinci randevu alınamaz.
- Geçmiş bir tarihe randevu alınamaz, geçmiş bir saat müsait olarak eklenemez.
- Derse 24 saatten az kaldıysa randevu iptal edilemez.
- İptal edilen ya da reddedilen randevunun saati yeniden boşa çıkar.
- Uygulama ödeme işlemi içermez; saatlik ücret yalnızca bilgi amaçlıdır.

Test edilebilir gereksinimlerin tam listesi ve ekranda görünen mesajlar için [GEREKSINIMLER.md](GEREKSINIMLER.md) dosyasına bakınız.

## Hızlı başlangıç

Python 3.9 veya üzeri gerekir. Proje klasöründe:

```
py -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Ardından tarayıcıda <http://127.0.0.1:5000> adresini açın. macOS ve Linux komutları, PowerShell ayarları ve sık karşılaşılan hatalar için [KURULUM.md](KURULUM.md) dosyasına bakınız.

Veritabanı ilk açılışta `instance/ozel_ders.db` olarak kendiliğinden oluşturulur. Boş veritabanıyla yeniden başlamak için uygulamayı durdurup `instance` klasörünü silin.

## Belgeler

| Dosya | İçerik |
|---|---|
| [KURULUM.md](KURULUM.md) | Adım adım kurulum ve sık karşılaşılan hatalar |
| [KULLANIM.md](KULLANIM.md) | Uygulamanın kısa kullanım kılavuzu |
| [GEREKSINIMLER.md](GEREKSINIMLER.md) | Test edilecek gereksinimler ve beklenen sonuçlar |

## Teknolojiler

- Python 3.9+
- Flask 3.1
- SQLite (Python ile birlikte gelir, ayrıca kurulmaz)

## Proje yapısı

```
├── app.py                  Uygulamanın giriş noktası, modül bağlama, erişim denetimi
├── database.py             Veritabanı tabloları ve bütün SQL sorguları
├── auth.py                 Kayıt, giriş, çıkış
├── teacher.py              Öğretmen paneli, profil, müsait saat, onay/red
├── randevu.py              Zaman hesapları ve 24 saat iptal kuralı
├── student.py              Öğretmen arama, randevu alma, randevularım, iptal
├── templates/
│   ├── base.html           Ortak sayfa düzeni ve menü
│   ├── kayit.html
│   ├── giris.html
│   ├── ogretmen_panel.html
│   ├── profil.html
│   ├── ogretmen_listesi.html
│   └── ogrenci_panel.html
├── static/
│   └── style.css           Ortak görünüm
├── requirements.txt
├── KURULUM.md
├── KULLANIM.md
└── GEREKSINIMLER.md
```

`instance/` klasörü (veritabanı ve oturum anahtarı) uygulama çalışınca oluşur ve projeye dahil edilmez.

## Ekip

| Üye | Sorumluluk | Dosyalar |
|---|---|---|
| Tuğba | Altyapı ve kurulum | `app.py`, `database.py`, `base.html`, `style.css`, `requirements.txt`, `KURULUM.md` |
| Sevim | Üyelik ve giriş | `auth.py`, `kayit.html`, `giris.html`, `KULLANIM.md` |
| Buse | Öğretmen tarafı ve randevu kuralları | `teacher.py`, `randevu.py`, `ogretmen_panel.html`, `profil.html` |
| Neslihan | Öğrenci tarafı ve randevu alma | `student.py`, `ogretmen_listesi.html`, `ogrenci_panel.html`, `GEREKSINIMLER.md` |