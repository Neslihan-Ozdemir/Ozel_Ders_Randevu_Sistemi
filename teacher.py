"""Öğretmen işlemleri: profil, müsait saatler, randevu onayı."""
import re
import sqlite3

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

import randevu
from auth import rol_gerekli
from database import veritabani_al

bp = Blueprint("teacher", __name__, url_prefix="/ogretmen")

BRANSLAR = ["Almanca", "Biyoloji", "Coğrafya", "Fizik", "İngilizce", "Kimya",
            "Matematik", "Müzik", "Tarih", "Türkçe", "Yazılım"]
# Dersler bir saat sürer ve saat başında başlar: 08:00, 09:00, ..., 21:00
DERS_SAATLERI = [f"{saat:02d}:00" for saat in range(8, 22)]
EN_YUKSEK_UCRET = 10000


@bp.route("/panel")
@rol_gerekli("ogretmen")
def panel():
    veritabani = veritabani_al()
    randevular = veritabani.execute(
        """SELECT r.*, k.ad AS ogrenci_ad, k.eposta AS ogrenci_eposta
           FROM randevular r JOIN kullanicilar k ON k.id = r.ogrenci_id
           WHERE r.ogretmen_id = ?
           ORDER BY r.durum <> 'beklemede', r.tarih, r.saat""",
        (g.kullanici["id"],),
    ).fetchall()
    saatler = veritabani.execute(
        """SELECT m.*, EXISTS (
               SELECT 1 FROM randevular r
               WHERE r.ogretmen_id = m.ogretmen_id AND r.tarih = m.tarih
                 AND r.saat = m.saat AND r.durum IN ('beklemede', 'onaylandi')
           ) AS dolu
           FROM musait_saatler m
           WHERE m.ogretmen_id = ? AND m.tarih || ' ' || m.saat > ?
           ORDER BY m.tarih, m.saat""",
        (g.kullanici["id"], randevu.simdi().strftime("%Y-%m-%d %H:%M")),
    ).fetchall()
    return render_template(
        "ogretmen_panel.html", randevular=randevular, saatler=saatler,
        ders_saatleri=DERS_SAATLERI, bugun=randevu.simdi().date().isoformat(),
    )


@bp.route("/profil", methods=["GET", "POST"])
@rol_gerekli("ogretmen")
def profil():
    if request.method == "POST":
        brans = request.form.get("brans", "")
        ucret = request.form.get("ucret", "").strip()
        if brans not in BRANSLAR:
            flash("Listeden bir branş seçin.", "hata")
        elif not re.fullmatch(r"[0-9]{1,5}", ucret) or not 1 <= int(ucret) <= EN_YUKSEK_UCRET:
            flash(f"Saatlik ücret 1 ile {EN_YUKSEK_UCRET} TL arasında tam sayı olmalıdır.", "hata")
        else:
            veritabani = veritabani_al()
            with veritabani:
                veritabani.execute(
                    "UPDATE kullanicilar SET brans = ?, ucret = ? WHERE id = ?",
                    (brans, int(ucret), g.kullanici["id"]),
                )
            flash("Profil kaydedildi.", "basari")
            return redirect(url_for("teacher.panel"))
    return render_template("profil.html", branslar=BRANSLAR, en_yuksek_ucret=EN_YUKSEK_UCRET)


@bp.route("/saat-ekle", methods=["POST"])
@rol_gerekli("ogretmen")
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
        veritabani = veritabani_al()
        try:
            with veritabani:
                veritabani.execute(
                    "INSERT INTO musait_saatler (ogretmen_id, tarih, saat) VALUES (?, ?, ?)",
                    (g.kullanici["id"], tarih, saat),
                )
            flash("Müsait saat eklendi.", "basari")
        except sqlite3.IntegrityError:
            flash("Bu saati daha önce eklediniz.", "hata")
    return redirect(url_for("teacher.panel"))


@bp.route("/randevu/<int:randevu_id>/<any(onayla, reddet):islem>", methods=["POST"])
@rol_gerekli("ogretmen")
def randevu_yanitla(randevu_id, islem):
    veritabani = veritabani_al()
    kayit = veritabani.execute(
        "SELECT * FROM randevular WHERE id = ? AND ogretmen_id = ?",
        (randevu_id, g.kullanici["id"]),
    ).fetchone()
    if kayit is None:
        flash("Randevu bulunamadı.", "hata")
    elif kayit["durum"] != "beklemede":
        flash("Yalnızca bekleyen randevular yanıtlanabilir.", "hata")
    elif islem == "onayla" and randevu.gecmis_mi(kayit["tarih"], kayit["saat"]):
        flash("Saati geçmiş randevu onaylanamaz.", "hata")
    else:
        yeni_durum = "onaylandi" if islem == "onayla" else "reddedildi"
        with veritabani:
            veritabani.execute(
                "UPDATE randevular SET durum = ? WHERE id = ? AND durum = 'beklemede'",
                (yeni_durum, randevu_id),
            )
        flash("Randevu onaylandı." if islem == "onayla" else "Randevu reddedildi.", "basari")
    return redirect(url_for("teacher.panel"))
