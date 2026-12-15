"""Özel Ders Randevu Sistemi - veritabanı katmanı.

Bütün SQL sorguları bu dosyadadır. Diğer modüller (auth, teacher, randevu,
student) SQL yazmaz, aşağıdaki fonksiyonları çağırır.

ORTAK KURALLAR
--------------
* tarih "YYYY-AA-GG" (2026-12-18), saat "SS:DD" (14:00) biçiminde metindir.
  HTML'deki <input type="date"> ve <input type="time"> bu biçimi üretir.
* Roller   : ROL_OGRETMEN ("ogretmen"), ROL_OGRENCI ("ogrenci")
* Durumlar : DURUM_BEKLEMEDE, DURUM_ONAYLANDI, DURUM_REDDEDILDI, DURUM_IPTAL
* "sifre" sütununa düz şifre değil, şifrenin özeti (hash) yazılır.
* "getir" fonksiyonları kayıt yoksa None, "listele" fonksiyonları boş liste
  döndürür. Satırlara kayit["ad"] ya da şablonda {{ kayit.ad }} ile erişilir.
* Yazma fonksiyonları başarısız olursa VeritabaniHatasi türünden hata verir.
  Hatanın metni kullanıcıya gösterilebilir: flash(str(hata), "hata")

KİM HANGİ FONKSİYONU KULLANIR
-----------------------------
auth.py    : kullanici_ekle, kullanici_eposta_ile_getir
teacher.py : kullanici_getir, ogretmen_profili_guncelle, musait_saat_ekle,
             musait_saatleri_listele, ogretmen_randevularini_listele,
             randevu_getir, randevu_durumu_guncelle
randevu.py : randevu_getir, ders_zamani, randevu_durumu_guncelle
student.py : ogretmenleri_listele, kullanici_getir, musait_saatleri_listele,
             ders_zamani, randevu_ekle, randevu_getir,
             ogrenci_randevularini_listele

BU DOSYADA OLMAYAN KURALLAR (ilgili modülün sorumluluğu)
--------------------------------------------------------
şifrenin en az 6 karakter olması (auth.py), 24 saat iptal kuralı (randevu.py),
geçmiş tarihe randevu alınamaması (student.py), randevunun giriş yapan
kullanıcıya ait olduğunun kontrolü (teacher.py, student.py).
"""

import math
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import current_app, g

VERI_KLASORU = Path(__file__).resolve().parent / "instance"
VARSAYILAN_VERITABANI = VERI_KLASORU / "ozel_ders.db"

ROL_OGRETMEN = "ogretmen"
ROL_OGRENCI = "ogrenci"
ROLLER = (ROL_OGRETMEN, ROL_OGRENCI)

DURUM_BEKLEMEDE = "beklemede"
DURUM_ONAYLANDI = "onaylandi"
DURUM_REDDEDILDI = "reddedildi"
DURUM_IPTAL = "iptal"
DURUMLAR = (DURUM_BEKLEMEDE, DURUM_ONAYLANDI, DURUM_REDDEDILDI, DURUM_IPTAL)

SEMA = """
CREATE TABLE IF NOT EXISTS kullanicilar (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ad            TEXT NOT NULL CHECK (length(trim(ad)) > 0),
    eposta        TEXT NOT NULL COLLATE NOCASE UNIQUE
                  CHECK (length(trim(eposta)) > 0),
    sifre         TEXT NOT NULL CHECK (length(sifre) > 0),
    rol           TEXT NOT NULL CHECK (rol IN ('ogretmen', 'ogrenci')),
    brans         TEXT,
    saatlik_ucret REAL CHECK (saatlik_ucret IS NULL OR saatlik_ucret >= 0)
);

CREATE TABLE IF NOT EXISTS musait_saatler (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ogretmen_id INTEGER NOT NULL REFERENCES kullanicilar (id),
    tarih       TEXT NOT NULL
                CHECK (tarih GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    saat        TEXT NOT NULL CHECK (saat GLOB '[0-9][0-9]:[0-9][0-9]'),
    UNIQUE (ogretmen_id, tarih, saat)
);

CREATE TABLE IF NOT EXISTS randevular (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ogrenci_id  INTEGER NOT NULL REFERENCES kullanicilar (id),
    ogretmen_id INTEGER NOT NULL REFERENCES kullanicilar (id),
    tarih       TEXT NOT NULL
                CHECK (tarih GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    saat        TEXT NOT NULL CHECK (saat GLOB '[0-9][0-9]:[0-9][0-9]'),
    durum       TEXT NOT NULL DEFAULT 'beklemede'
                CHECK (durum IN ('beklemede', 'onaylandi', 'reddedildi', 'iptal'))
);

-- Aynı öğretmenin aynı saatinde en fazla bir aktif randevu olabilir.
-- Reddedilen ve iptal edilen randevular saati tekrar boşa çıkarır.
CREATE UNIQUE INDEX IF NOT EXISTS tek_aktif_randevu
    ON randevular (ogretmen_id, tarih, saat)
    WHERE durum IN ('beklemede', 'onaylandi');
"""


# --- Hatalar ---------------------------------------------------------------

class VeritabaniHatasi(Exception):
    """Bu modülün bilerek verdiği bütün hataların ortak türü."""


class GecersizVeri(VeritabaniHatasi):
    """Eksik ya da yanlış biçimde veri gönderildi."""


class KayitBulunamadi(VeritabaniHatasi):
    """İşlem yapılmak istenen kayıt yok."""


class EpostaKayitli(VeritabaniHatasi):
    """Bu e-posta ile daha önce kayıt olunmuş."""


class SaatZatenEkli(VeritabaniHatasi):
    """Öğretmen bu müsait saati daha önce eklemiş."""


class SaatDolu(VeritabaniHatasi):
    """Seçilen saatte aktif bir randevu var."""


# --- Bağlantı yönetimi -----------------------------------------------------

def _arama_metni(metin):
    """Büyük/küçük harf ve i/ı farkını kaldırır (SQLite bunu Türkçede yapamaz)."""
    if metin is None:
        return None
    for harf in "İIı":
        metin = metin.replace(harf, "i")
    return metin.strip().lower()


def baglanti_ac(yol):
    """Verilen dosyaya, ayarları yapılmış yeni bir SQLite bağlantısı açar."""
    baglanti = sqlite3.connect(str(yol))
    baglanti.row_factory = sqlite3.Row
    # SQLite yabancı anahtarları her bağlantıda ayrıca açmayı gerektirir.
    baglanti.execute("PRAGMA foreign_keys = ON")
    baglanti.create_function("arama_metni", 1, _arama_metni)
    return baglanti


def baglanti_al():
    """Geçerli isteğin bağlantısını döndürür, yoksa açar."""
    if "veritabani" not in g:
        g.veritabani = baglanti_ac(current_app.config["VERITABANI"])
    return g.veritabani


def baglanti_kapat(_hata=None):
    """İstek bitince bağlantıyı kapatır. Flask tarafından çağrılır."""
    baglanti = g.pop("veritabani", None)
    if baglanti is not None:
        baglanti.close()


def veritabani_olustur(yol=VARSAYILAN_VERITABANI):
    """Dosyayı ve eksik tabloları oluşturur. Var olan verileri silmez."""
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    baglanti = baglanti_ac(yol)
    try:
        baglanti.executescript(SEMA)
    finally:
        baglanti.close()


# --- Ortak yardımcılar -----------------------------------------------------

def _yaz(sorgu, degerler, benzersizlik_hatasi=None):
    """INSERT/UPDATE çalıştırır, kaydeder; hata olursa değişikliği geri alır."""
    baglanti = baglanti_al()
    try:
        with baglanti:
            return baglanti.execute(sorgu, degerler)
    except sqlite3.IntegrityError as hata:
        if benzersizlik_hatasi is not None and "UNIQUE" in str(hata):
            raise benzersizlik_hatasi from hata
        raise GecersizVeri("Gönderilen bilgiler geçerli değil.") from hata


def _dolu_metin(deger, alan_adi):
    """Boşlukları kırpılmış metni döndürür, boşsa GecersizVeri verir."""
    metin = deger.strip() if isinstance(deger, str) else ""
    if not metin:
        raise GecersizVeri(f"{alan_adi} boş bırakılamaz.")
    return metin


def _rol_kontrol(kullanici_id, rol):
    """Kullanıcının var olduğunu ve beklenen rolde olduğunu doğrular."""
    kullanici = kullanici_getir(kullanici_id)
    if kullanici is None or kullanici["rol"] != rol:
        kisi = "Öğretmen" if rol == ROL_OGRETMEN else "Öğrenci"
        raise KayitBulunamadi(f"{kisi} bulunamadı.")


def ders_zamani(tarih, saat):
    """"2026-12-18" ve "14:00" metinlerini datetime nesnesine çevirir.

    Biçim yanlışsa ya da böyle bir tarih yoksa GecersizVeri verir.
    24 saat ve geçmiş tarih kontrolleri bu sonuç üzerinden yapılabilir.
    """
    metin = f"{tarih} {saat}"
    bicim = "%Y-%m-%d %H:%M"
    try:
        zaman = datetime.strptime(metin, bicim)
    except ValueError:
        zaman = None
    # strptime "2026-1-5" yazımını da kabul eder; tek biçim kullanılmalı.
    if zaman is None or zaman.isoformat(" ", "minutes") != metin:
        raise GecersizVeri("Tarih veya saat geçerli değil.")
    return zaman


# --- Kullanıcılar ----------------------------------------------------------

def kullanici_ekle(ad, eposta, sifre_ozeti, rol):
    """Yeni kullanıcı ekler, id değerini döndürür.

    sifre_ozeti: werkzeug.security.generate_password_hash(sifre) sonucu.
    Hatalar: GecersizVeri, EpostaKayitli
    """
    ad = _dolu_metin(ad, "Ad")
    eposta = _dolu_metin(eposta, "E-posta").lower()
    sifre_ozeti = _dolu_metin(sifre_ozeti, "Şifre")
    if rol not in ROLLER:
        raise GecersizVeri("Rol öğretmen veya öğrenci olmalıdır.")
    return _yaz(
        "INSERT INTO kullanicilar (ad, eposta, sifre, rol) VALUES (?, ?, ?, ?)",
        (ad, eposta, sifre_ozeti, rol),
        EpostaKayitli("Bu e-posta adresi zaten kayıtlı."),
    ).lastrowid


def kullanici_getir(kullanici_id):
    """Kullanıcıyı id ile getirir, yoksa None döndürür."""
    return baglanti_al().execute(
        "SELECT * FROM kullanicilar WHERE id = ?", (kullanici_id,)
    ).fetchone()


def kullanici_eposta_ile_getir(eposta):
    """Kullanıcıyı e-posta ile getirir (büyük/küçük harf fark etmez)."""
    return baglanti_al().execute(
        "SELECT * FROM kullanicilar WHERE eposta = ?", ((eposta or "").strip(),)
    ).fetchone()


def ogretmen_profili_guncelle(ogretmen_id, brans, saatlik_ucret):
    """Öğretmenin branşını ve saatlik ücretini kaydeder.

    Hatalar: GecersizVeri, KayitBulunamadi
    """
    brans = _dolu_metin(brans, "Branş")
    try:
        ucret = float(saatlik_ucret)
    except (TypeError, ValueError):
        ucret = math.nan
    if not math.isfinite(ucret) or ucret < 0:
        raise GecersizVeri("Saatlik ücret 0 veya daha büyük bir sayı olmalıdır.")
    _rol_kontrol(ogretmen_id, ROL_OGRETMEN)
    _yaz(
        "UPDATE kullanicilar SET brans = ?, saatlik_ucret = ? WHERE id = ?",
        (brans, ucret, ogretmen_id),
    )


def ogretmenleri_listele(brans=None):
    """Öğretmenleri ada göre listeler.

    brans verilirse branşında bu metin geçenler gelir; "ing" araması
    "İngilizce" branşını bulur. Sonuçta şifre ve e-posta yer almaz.
    """
    return baglanti_al().execute(
        """
        SELECT id, ad, brans, saatlik_ucret
        FROM kullanicilar
        WHERE rol = ?
          AND (? = '' OR instr(arama_metni(brans), ?) > 0)
        ORDER BY ad, id
        """,
        (ROL_OGRETMEN, _arama_metni(brans or ""), _arama_metni(brans or "")),
    ).fetchall()


# --- Müsait saatler --------------------------------------------------------

def musait_saat_ekle(ogretmen_id, tarih, saat):
    """Öğretmene müsait saat ekler, id değerini döndürür.

    Hatalar: GecersizVeri, KayitBulunamadi, SaatZatenEkli
    """
    ders_zamani(tarih, saat)
    _rol_kontrol(ogretmen_id, ROL_OGRETMEN)
    return _yaz(
        "INSERT INTO musait_saatler (ogretmen_id, tarih, saat) VALUES (?, ?, ?)",
        (ogretmen_id, tarih, saat),
        SaatZatenEkli("Bu saati daha önce eklediniz."),
    ).lastrowid


def musait_saatleri_listele(ogretmen_id, sadece_bos=False):
    """Öğretmenin saatlerini tarih sırasıyla listeler.

    sadece_bos=True verilirse aktif randevusu olan saatler listelenmez.
    Geçmiş saatler elenmez; bu kontrol çağıran modüldedir.
    """
    return baglanti_al().execute(
        """
        SELECT m.id, m.ogretmen_id, m.tarih, m.saat
        FROM musait_saatler AS m
        WHERE m.ogretmen_id = ?
          AND (? = 0 OR NOT EXISTS (
                SELECT 1 FROM randevular AS r
                WHERE r.ogretmen_id = m.ogretmen_id
                  AND r.tarih = m.tarih
                  AND r.saat = m.saat
                  AND r.durum IN ('beklemede', 'onaylandi')))
        ORDER BY m.tarih, m.saat
        """,
        (ogretmen_id, int(sadece_bos)),
    ).fetchall()


# --- Randevular ------------------------------------------------------------

_RANDEVU_SORGUSU = """
    SELECT r.id, r.ogrenci_id, r.ogretmen_id, r.tarih, r.saat, r.durum,
           ogrenci.ad AS ogrenci_adi, ogretmen.ad AS ogretmen_adi,
           ogretmen.brans, ogretmen.saatlik_ucret
    FROM randevular AS r
    JOIN kullanicilar AS ogrenci ON ogrenci.id = r.ogrenci_id
    JOIN kullanicilar AS ogretmen ON ogretmen.id = r.ogretmen_id
"""


def randevu_ekle(ogrenci_id, ogretmen_id, tarih, saat):
    """"beklemede" durumunda randevu oluşturur, id değerini döndürür.

    Saat, öğretmenin eklediği müsait saatlerden biri olmalıdır.
    Hatalar: GecersizVeri, KayitBulunamadi, SaatDolu
    """
    ders_zamani(tarih, saat)
    _rol_kontrol(ogrenci_id, ROL_OGRENCI)
    _rol_kontrol(ogretmen_id, ROL_OGRETMEN)
    saat_var = baglanti_al().execute(
        "SELECT 1 FROM musait_saatler"
        " WHERE ogretmen_id = ? AND tarih = ? AND saat = ?",
        (ogretmen_id, tarih, saat),
    ).fetchone()
    if saat_var is None:
        raise KayitBulunamadi("Öğretmenin böyle bir müsait saati yok.")
    return _yaz(
        "INSERT INTO randevular (ogrenci_id, ogretmen_id, tarih, saat, durum)"
        " VALUES (?, ?, ?, ?, ?)",
        (ogrenci_id, ogretmen_id, tarih, saat, DURUM_BEKLEMEDE),
        SaatDolu("Bu saat dolu, lütfen başka bir saat seçin."),
    ).lastrowid


def randevu_getir(randevu_id):
    """Randevuyu öğrenci ve öğretmen adıyla getirir, yoksa None döndürür."""
    return baglanti_al().execute(
        _RANDEVU_SORGUSU + " WHERE r.id = ?", (randevu_id,)
    ).fetchone()


def ogretmen_randevularini_listele(ogretmen_id):
    """Öğretmene gelen bütün randevuları tarih sırasıyla listeler."""
    return baglanti_al().execute(
        _RANDEVU_SORGUSU + " WHERE r.ogretmen_id = ? ORDER BY r.tarih, r.saat, r.id",
        (ogretmen_id,),
    ).fetchall()


def ogrenci_randevularini_listele(ogrenci_id):
    """Öğrencinin bütün randevularını tarih sırasıyla listeler."""
    return baglanti_al().execute(
        _RANDEVU_SORGUSU + " WHERE r.ogrenci_id = ? ORDER BY r.tarih, r.saat, r.id",
        (ogrenci_id,),
    ).fetchall()


def randevu_durumu_guncelle(randevu_id, yeni_durum):
    """Randevunun durumunu değiştirir.

    Hangi durumdan hangisine geçilebileceğine çağıran modül karar verir.
    Hatalar: GecersizVeri, KayitBulunamadi, SaatDolu
    """
    if yeni_durum not in DURUMLAR:
        raise GecersizVeri("Randevu durumu geçerli değil.")
    sonuc = _yaz(
        "UPDATE randevular SET durum = ? WHERE id = ?",
        (yeni_durum, randevu_id),
        SaatDolu("Bu saatte başka bir aktif randevu var."),
    )
    if sonuc.rowcount == 0:
        raise KayitBulunamadi("Randevu bulunamadı.")


if __name__ == "__main__":
    veritabani_olustur()
    print(f"Veritabanı hazır: {VARSAYILAN_VERITABANI}")
