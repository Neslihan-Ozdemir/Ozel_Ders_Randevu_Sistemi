# Entegrasyon Kuralları (Sevim, Buse, Neslihan için)

Ekip içi nottur, teslim paketine girmez. Veritabanı fonksiyonlarının ayrıntısı `database.py` dosyasının başında ve her fonksiyonun açıklamasındadır.

## 1. Kesinleşmesi gereken adlar

`app.py` menüyü ve yönlendirmeleri bu adlarla kurar. Adres (URL) serbesttir, **Blueprint ve fonksiyon adı** aynı olmalıdır.

| Dosya | Blueprint | Zorunlu sayfa fonksiyonları |
|---|---|---|
| auth.py (Sevim) | `auth_bp = Blueprint("auth", __name__)` | `giris`, `kayit`, `cikis` |
| teacher.py (Buse) | `teacher_bp = Blueprint("teacher", __name__)` | `panel`, `profil` |
| student.py (Neslihan) | `student_bp = Blueprint("student", __name__)` | `panel`, `ogretmen_listesi` |

Dosyayı `app.py` ile aynı klasöre koyup uygulamayı yeniden başlatın; `app.py`'yi değiştirmeye gerek yok. Terminalde modülünüzle ilgili uyarı kalmadıysa bağlanmıştır.

## 2. Herkes için kurallar

- `app.py`'den import yapmayın (döngüsel import olur). `import database` yeterlidir.
- SQL yazmayın; eksik bir sorgu varsa Tuğba'ya söyleyin.
- Roller `"ogretmen"` / `"ogrenci"`, durumlar `beklemede`, `onaylandi`, `reddedildi`, `iptal`. Elle yazmak yerine `database.ROL_OGRETMEN`, `database.DURUM_IPTAL` gibi sabitleri kullanın.
- Veri değiştiren her işlem (onayla, reddet, iptal et, randevu al) `method="post"` formuyla yapılır, bağlantıyla değil.
- Giriş yapan kullanıcı: Python'da `g.kullanici["id"]`, şablonda `{{ kullanici.ad }}`.
- Mesaj türleri: `flash("...", "basari")`, `"hata"`, `"uyari"`, `"bilgi"`.
- Hataları şöyle yakalayın:

```python
try:
    database.musait_saat_ekle(g.kullanici["id"], tarih, saat)
    flash("Saat eklendi.", "basari")
except database.VeritabaniHatasi as hata:
    flash(str(hata), "hata")
```

## 3. Sayfa şablonu

```html
{% extends "base.html" %}
{% block baslik %}Randevularım{% endblock %}
{% block icerik %}
<h1>Randevularım</h1>
<div class="tablo-kapsayici"><table>...</table></div>
<span class="durum durum-{{ r.durum }}">{{ r.durum|durum_adi }}</span>
{% endblock %}
```

Hazır CSS sınıflarının listesi `static/style.css` dosyasının başındadır.

## 4. Kişiye özel notlar

**Sevim**
- Şifreyi özetleyerek kaydedin: `database.kullanici_ekle(ad, eposta, generate_password_hash(sifre), rol)`. Girişte `check_password_hash(kullanici["sifre"], sifre)`. İkisi de `werkzeug.security` içindedir ve Flask ile gelir.
- Girişte `session["kullanici_id"]` ve `session["rol"]` yazın, çıkışta `session.clear()` çağırın.
- Panellere girişsiz ya da yanlış rolle erişimi `app.py` engelliyor; ayrıca decorator yazmanız gerekmez.
- Sizde kalan kural: şifre en az 6 karakter.

**Buse**
- `randevu_iptal_et(randevu_id)`: başarılıysa `True`, 24 saat kuralına takılırsa `False`. Ders zamanı için `database.ders_zamani(r["tarih"], r["saat"])`, kayıt için `database.randevu_durumu_guncelle(randevu_id, database.DURUM_IPTAL)`.
- Onay/ret öncesinde randevunun `ogretmen_id` değerinin giriş yapan öğretmene ait ve durumunun `beklemede` olduğunu kontrol edin.

**Neslihan**
- Boş saatler: `database.musait_saatleri_listele(ogretmen_id, sadece_bos=True)`. Geçmiş saatleri siz elersiniz; `randevu_ekle` çağırmadan önce de `ders_zamani(...)` ile tekrar kontrol edin.
- Dolu saatte `randevu_ekle`, `database.SaatDolu` hatası verir.
- İptal etmeden önce randevunun `ogrenci_id` değerinin giriş yapan öğrenciye ait olduğunu kontrol edin. `randevu_iptal_et` yalnızca id aldığı için bunu bilemez.

## 5. Birlikte onaylanacak kararlar

1. `kullanicilar` tablosuna `brans` ve `saatlik_ucret` eklendi. Dokümandaki tablo listesinde yoktu, ama profil ve branş araması bunlarsız yapılamıyor.
2. Reddedilen veya iptal edilen randevunun saati yeniden boşa çıkar.
3. Beklemedeki randevu da saati dolu sayar.

## 6. Zip hazırlarken

`venv`, `instance` ve `__pycache__` klasörlerini eklemeyin. `instance` içinde deneme kullanıcıları ve oturum anahtarı bulunur.
