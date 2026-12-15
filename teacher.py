"""Öğretmen işlemleri: profil, müsait saatler, randevu onayı.

Giriş ve rol kontrolünü app.py yapar: bu dosyadaki bütün sayfalara yalnızca
giriş yapmış öğretmenler girebilir. Giriş yapan öğretmen g.kullanici içindedir.
"""
import re

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

import database
import randevu

teacher_bp = Blueprint("teacher", __name__, url_prefix="/ogretmen")

BRANSLAR = ["Almanca", "Biyoloji", "Coğrafya", "Fizik", "İngilizce", "Kimya",
            "Matematik", "Müzik", "Tarih", "Türkçe", "Yazılım"]
# Dersler bir saat sürer ve saat başında başlar: 08:00, 09:00, ..., 21:00
DERS_SAATLERI = [f"{saat:02d}:00" for saat in range(8, 22)]
EN_YUKSEK_UCRET = 10000


@teacher_bp.route("/panel")
def panel():
    ogretmen_id = g.kullanici["id"]

    randevular = []
    for r in database.ogretmen_randevularini_listele(ogretmen_id):
        ogrenci = database.kullanici_getir(r["ogrenci_id"])
        kayit = dict(r)
        kayit["ogrenci_ad"] = r["ogrenci_adi"]
        kayit["ogrenci_eposta"] = ogrenci["eposta"] if ogrenci else ""
        randevular.append(kayit)
    # Önce bekleyenler, sonra tarih ve saat sırası
    randevular.sort(key=lambda r: (r["durum"] != database.DURUM_BEKLEMEDE,
                                   r["tarih"], r["saat"]))

    bos_idler = {s["id"] for s in database.musait_saatleri_listele(ogretmen_id,
                                                                   sadece_bos=True)}
    saatler = []
    for s in database.musait_saatleri_listele(ogretmen_id):
        if randevu.gecmis_mi(s["tarih"], s["saat"]):
            continue
        kayit = dict(s)
        kayit["dolu"] = s["id"] not in bos_idler
        saatler.append(kayit)

    return render_template(
        "ogretmen_panel.html", randevular=randevular, saatler=saatler,
        ders_saatleri=DERS_SAATLERI, bugun=randevu.simdi().date().isoformat(),
    )


@teacher_bp.route("/profil", methods=["GET", "POST"])
def profil():
    if request.method == "POST":
        brans = request.form.get("brans", "")
        ucret = request.form.get("ucret", "").strip()
        if brans not in BRANSLAR:
            flash("Listeden bir branş seçin.", "hata")
        elif not re.fullmatch(r"[0-9]{1,5}", ucret) or not 1 <= int(ucret) <= EN_YUKSEK_UCRET:
            flash(f"Saatlik ücret 1 ile {EN_YUKSEK_UCRET} TL arasında tam sayı olmalıdır.", "hata")
        else:
            try:
                database.ogretmen_profili_guncelle(g.kullanici["id"], brans, int(ucret))
            except database.VeritabaniHatasi as hata:
                flash(str(hata), "hata")
            else:
                flash("Profil kaydedildi.", "basari")
                return redirect(url_for("teacher.panel"))
    return render_template("profil.html", branslar=BRANSLAR, en_yuksek_ucret=EN_YUKSEK_UCRET)


@teacher_bp.route("/saat-ekle", methods=["POST"])
def saat_ekle():
    if not g.kullanici["brans"]:
        flash("Saat eklemeden önce profilinizi doldurun.", "hata")
        return redirect(url_for("teacher.profil"))

    saat = request.form.get("saat", "")
    try:
        # Tarihi tek biçime (YYYY-AA-GG) getirir; sıralama ve karşılaştırma buna dayanır.
        tarih = randevu.ders_zamani(request.form.get("tarih", ""), saat).date().isoformat()
    except ValueError:
        tarih = None

    if tarih is None or saat not in DERS_SAATLERI:
        flash("Geçerli bir tarih ve saat seçin.", "hata")
    elif randevu.gecmis_mi(tarih, saat):
        flash("Geçmiş bir tarih veya saat eklenemez.", "hata")
    else:
        try:
            database.musait_saat_ekle(g.kullanici["id"], tarih, saat)
            flash("Müsait saat eklendi.", "basari")
        except database.VeritabaniHatasi as hata:
            # SaatZatenEkli: "Bu saati daha önce eklediniz."
            flash(str(hata), "hata")
    return redirect(url_for("teacher.panel"))


@teacher_bp.route("/randevu/<int:randevu_id>/<any(onayla, reddet):islem>", methods=["POST"])
def randevu_yanitla(randevu_id, islem):
    kayit = database.randevu_getir(randevu_id)
    if kayit is None or kayit["ogretmen_id"] != g.kullanici["id"]:
        flash("Randevu bulunamadı.", "hata")
    elif kayit["durum"] != database.DURUM_BEKLEMEDE:
        flash("Yalnızca bekleyen randevular yanıtlanabilir.", "hata")
    elif islem == "onayla" and randevu.gecmis_mi(kayit["tarih"], kayit["saat"]):
        flash("Saati geçmiş randevu onaylanamaz.", "hata")
    else:
        yeni_durum = (database.DURUM_ONAYLANDI if islem == "onayla"
                      else database.DURUM_REDDEDILDI)
        try:
            database.randevu_durumu_guncelle(randevu_id, yeni_durum)
        except database.VeritabaniHatasi as hata:
            flash(str(hata), "hata")
        else:
            flash("Randevu onaylandı." if islem == "onayla" else "Randevu reddedildi.", "basari")
    return redirect(url_for("teacher.panel"))