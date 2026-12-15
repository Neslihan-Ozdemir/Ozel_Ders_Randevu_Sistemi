"""Öğrenci tarafı: öğretmen arama, randevu alma, randevularım ve iptal.

Sayfalar (app.py'deki MODULLER tablosuyla aynı adlar):
    student.ogretmen_listesi  -> /ogrenci/ogretmenler
    student.panel             -> /ogrenci/panel

Giriş ve rol kontrolünü app.py yapar: bu dosyadaki bütün sayfalara yalnızca
giriş yapmış öğrenciler girebilir. Giriş yapan öğrenci g.kullanici içindedir.

Bu dosyadaki kurallar:
    * Geçmiş tarihe randevu alınamaz (randevu_al).
    * Dolu saate ikinci randevu alınamaz (veritabanı SaatDolu hatası verir).
    * Öğrenci yalnızca kendi randevusunu iptal edebilir (randevu_iptal).
    * 24 saat kuralı Buse'nin randevu_iptal_et() fonksiyonundadır.
"""

from datetime import datetime

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

import database

try:
    from randevu import randevu_iptal_et
except ModuleNotFoundError as hata:
    if hata.name != "randevu":
        raise
    # Buse'nin randevu.py dosyası eklenene kadar iptal devre dışıdır.
    randevu_iptal_et = None

student_bp = Blueprint("student", __name__)

AKTIF_DURUMLAR = (database.DURUM_BEKLEMEDE, database.DURUM_ONAYLANDI)


def gecmis_mi(tarih, saat):
    """Ders zamanı şu andan önceyse ya da şu ansa True döndürür."""
    return database.ders_zamani(tarih, saat) <= datetime.now()


def _ogretmen_getir(ogretmen_id):
    """Öğretmeni getirir; kayıt yoksa ya da öğretmen değilse None döndürür."""
    if ogretmen_id is None:
        return None
    kullanici = database.kullanici_getir(ogretmen_id)
    if kullanici is None or kullanici["rol"] != database.ROL_OGRETMEN:
        return None
    return kullanici


@student_bp.route("/ogrenci/ogretmenler")
def ogretmen_listesi():
    """Öğretmenleri branşa göre arar; seçilen öğretmenin boş saatlerini gösterir."""
    brans = request.args.get("brans", "").strip()
    ogretmenler = database.ogretmenleri_listele(brans)

    secili_ogretmen = _ogretmen_getir(request.args.get("ogretmen_id", type=int))
    bos_saatler = []
    if secili_ogretmen is not None:
        bos_saatler = [
            s for s in database.musait_saatleri_listele(secili_ogretmen["id"],
                                                         sadece_bos=True)
            if not gecmis_mi(s["tarih"], s["saat"])
        ]

    return render_template(
        "ogretmen_listesi.html",
        brans=brans,
        ogretmenler=ogretmenler,
        secili_ogretmen=secili_ogretmen,
        bos_saatler=bos_saatler,
    )


@student_bp.route("/ogrenci/randevu-al", methods=["POST"])
def randevu_al():
    """Seçilen boş saate "beklemede" durumunda randevu oluşturur."""
    ogretmen_id = request.form.get("ogretmen_id", type=int)
    tarih = request.form.get("tarih", "")
    saat = request.form.get("saat", "")
    geri_don = redirect(url_for("student.ogretmen_listesi",
                                ogretmen_id=ogretmen_id,
                                brans=request.form.get("brans", "")))

    if _ogretmen_getir(ogretmen_id) is None:
        flash("Öğretmen bulunamadı.", "hata")
        return geri_don

    try:
        if gecmis_mi(tarih, saat):
            flash("Geçmiş bir tarihe randevu alınamaz.", "hata")
            return geri_don
        database.randevu_ekle(g.kullanici["id"], ogretmen_id, tarih, saat)
    except database.VeritabaniHatasi as hata:
        # SaatDolu: "Bu saat dolu, lütfen başka bir saat seçin."
        flash(str(hata), "hata")
        return geri_don

    flash("Randevu isteğiniz öğretmene gönderildi. Onay bekleniyor.", "basari")
    return redirect(url_for("student.panel"))


@student_bp.route("/ogrenci/panel")
def panel():
    """Öğrencinin bütün randevularını listeler (Randevularım)."""
    randevular = database.ogrenci_randevularini_listele(g.kullanici["id"])
    return render_template(
        "ogrenci_panel.html",
        randevular=randevular,
        aktif_durumlar=AKTIF_DURUMLAR,
        iptal_hazir=randevu_iptal_et is not None,
    )


@student_bp.route("/ogrenci/randevu/<int:randevu_id>/iptal", methods=["POST"])
def randevu_iptal(randevu_id):
    """Öğrencinin kendi randevusunu iptal eder; 24 saat kuralı randevu.py'dedir."""
    randevu = database.randevu_getir(randevu_id)
    # Başkasının randevusunun varlığı da belli edilmez.
    if randevu is None or randevu["ogrenci_id"] != g.kullanici["id"]:
        abort(404)

    if randevu["durum"] not in AKTIF_DURUMLAR:
        flash("Bu randevu zaten iptal edilmiş ya da reddedilmiş.", "uyari")
        return redirect(url_for("student.panel"))

    if randevu_iptal_et is None:
        flash("İptal özelliği henüz hazır değil.", "uyari")
        return redirect(url_for("student.panel"))

    try:
        iptal_edildi = randevu_iptal_et(randevu_id)
    except database.VeritabaniHatasi as hata:
        flash(str(hata), "hata")
        return redirect(url_for("student.panel"))

    if iptal_edildi:
        flash("Randevunuz iptal edildi.", "basari")
    else:
        flash("Derse 24 saatten az kaldığı için randevu iptal edilemez.", "hata")
    return redirect(url_for("student.panel"))