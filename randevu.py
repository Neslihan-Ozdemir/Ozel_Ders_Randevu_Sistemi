"""Randevu kuralları: zaman hesapları ve iptal."""
from datetime import datetime, timedelta

from database import veritabani_al

IPTAL_SINIRI = timedelta(hours=24)
GECERLI_DURUMLAR = ("beklemede", "onaylandi")


def simdi():
    """Şu anki zaman. Testler zamanı sabitlemek için bu fonksiyonu değiştirir."""
    return datetime.now()


def ders_zamani(tarih, saat):
    """'2026-12-18' ve '14:00' değerlerini datetime'a çevirir. Hatalıysa ValueError verir."""
    return datetime.strptime(f"{tarih} {saat}", "%Y-%m-%d %H:%M")


def gecmis_mi(tarih, saat):
    return ders_zamani(tarih, saat) <= simdi()


def iptal_suresi_var_mi(tarih, saat):
    """Derse 24 saat veya daha fazla varsa True."""
    return ders_zamani(tarih, saat) - simdi() >= IPTAL_SINIRI


def randevu_iptal_et(randevu_id):
    """Randevuyu iptal eder.

    Başarılıysa True döner. Derse 24 saatten az kaldıysa, randevu yoksa ya da
    zaten iptal edilmiş/reddedilmişse hiçbir şeyi değiştirmeden False döner.
    """
    veritabani = veritabani_al()
    randevu = veritabani.execute(
        "SELECT * FROM randevular WHERE id = ?", (randevu_id,)
    ).fetchone()
    if randevu is None or randevu["durum"] not in GECERLI_DURUMLAR:
        return False
    if not iptal_suresi_var_mi(randevu["tarih"], randevu["saat"]):
        return False
    with veritabani:
        veritabani.execute(
            "UPDATE randevular SET durum = 'iptal' WHERE id = ?", (randevu_id,)
        )
    return True
