"""Üyelik ve giriş modülü (Sevim).

Kayıt, giriş ve çıkış sayfaları bu dosyadadır. app.py bu dosyayı kendisi
bulur ve içindeki auth_bp Blueprint'ini uygulamaya bağlar.

Ekip kuralları (ENTEGRASYON.md):
* SQL yazılmaz; database.py'deki fonksiyonlar kullanılır.
* Girişte session["kullanici_id"] ve session["rol"] yazılır,
  çıkışta session.clear() çağrılır.
* Panellere giriş ve rol denetimini app.py yapar.

Şablonlara gönderilen değişkenler:
* kayit.html : form (ad, eposta, rol), roller, sifre_en_az
* giris.html : form (eposta)
"""

import re

from flask import (Blueprint, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import database

auth_bp = Blueprint("auth", __name__)

SIFRE_EN_AZ = 6

# "ad@alan.uzanti" biçimi: içinde boşluk yok, tek @ var, @'ten sonra nokta var.
EPOSTA_BICIMI = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Formdaki seçenekler: değer -> ekranda görünen ad
ROL_ADLARI = {
    database.ROL_OGRETMEN: "Öğretmen",
    database.ROL_OGRENCI: "Öğrenci",
}


def kayit_hatalari(ad, eposta, sifre, rol):
    """Kayıt formundaki hataları liste olarak döndürür; hata yoksa boş liste."""
    hatalar = []
    if not ad:
        hatalar.append("Ad boş bırakılamaz.")
    if not eposta:
        hatalar.append("E-posta boş bırakılamaz.")
    elif not EPOSTA_BICIMI.match(eposta):
        hatalar.append("Geçerli bir e-posta adresi girin.")
    if len(sifre) < SIFRE_EN_AZ:
        hatalar.append(f"Şifre en az {SIFRE_EN_AZ} karakter olmalıdır.")
    if rol not in database.ROLLER:
        hatalar.append("Rol öğretmen veya öğrenci olmalıdır.")
    return hatalar


@auth_bp.route("/kayit", methods=["GET", "POST"])
def kayit():
    """Yeni kullanıcı kaydı. Başarılı kayıttan sonra giriş sayfasına gönderir."""
    if g.kullanici is not None:
        return redirect(url_for("ana_sayfa"))

    form = {"ad": "", "eposta": "", "rol": ""}
    if request.method == "POST":
        ad = request.form.get("ad", "").strip()
        eposta = request.form.get("eposta", "").strip().lower()
        sifre = request.form.get("sifre", "")
        rol = request.form.get("rol", "")
        form = {"ad": ad, "eposta": eposta, "rol": rol}

        hatalar = kayit_hatalari(ad, eposta, sifre, rol)
        if not hatalar:
            try:
                database.kullanici_ekle(
                    ad, eposta, generate_password_hash(sifre), rol
                )
            except database.VeritabaniHatasi as hata:
                # Örneğin EpostaKayitli: "Bu e-posta adresi zaten kayıtlı."
                hatalar.append(str(hata))
            else:
                flash("Kayıt başarılı. Şimdi giriş yapabilirsiniz.", "basari")
                return redirect(url_for("auth.giris"))

        for hata in hatalar:
            flash(hata, "hata")

    return render_template(
        "kayit.html", form=form, roller=ROL_ADLARI, sifre_en_az=SIFRE_EN_AZ
    )


@auth_bp.route("/giris", methods=["GET", "POST"])
def giris():
    """E-posta ve şifreyle giriş. Başarılı girişte kişiyi paneline gönderir."""
    if g.kullanici is not None:
        return redirect(url_for("ana_sayfa"))

    form = {"eposta": ""}
    if request.method == "POST":
        eposta = request.form.get("eposta", "").strip()
        sifre = request.form.get("sifre", "")
        form = {"eposta": eposta}

        if not eposta or not sifre:
            flash("E-posta ve şifre boş bırakılamaz.", "hata")
        else:
            kullanici = database.kullanici_eposta_ile_getir(eposta)
            if kullanici is None or not check_password_hash(
                kullanici["sifre"], sifre
            ):
                flash("E-posta veya şifre hatalı.", "hata")
            else:
                session.clear()
                session["kullanici_id"] = kullanici["id"]
                session["rol"] = kullanici["rol"]
                flash(f"Hoş geldiniz, {kullanici['ad']}.", "basari")
                # ana_sayfa, kişiyi rolüne göre kendi paneline yönlendirir.
                return redirect(url_for("ana_sayfa"))

    return render_template("giris.html", form=form)


@auth_bp.route("/cikis")
def cikis():
    """Oturumu kapatır ve giriş sayfasına gönderir."""
    session.clear()
    flash("Çıkış yaptınız.", "bilgi")
    return redirect(url_for("auth.giris"))
