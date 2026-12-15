"""Özel Ders Randevu Sistemi - uygulamanın giriş noktası.

Çalıştırma: python app.py   ->   http://127.0.0.1:5000

Bu dosya Flask uygulamasını kurar, veritabanını hazırlar, auth/teacher/student
modüllerini bağlar ve panellere erişimi denetler.

DİĞER MODÜLLERDEN BEKLENENLER
-----------------------------
Her modül, adı aşağıdaki MODULLER tablosunda yazan bir Blueprint tanımlar:

    from flask import Blueprint
    teacher_bp = Blueprint("teacher", __name__)

    @teacher_bp.route("/ogretmen/panel")
    def panel(): ...                        # endpoint adı: "teacher.panel"

Dosyası henüz olmayan modül uyarı yazılarak atlanır; dosya eklendiğinde
app.py'de değişiklik yapmadan bağlanır. Dosya var ama hatalıysa uygulama
açılmaz ve gerçek hata görünür.

OTURUM: auth.py başarılı girişte session["kullanici_id"] ve session["rol"]
değerlerini yazar, çıkışta session.clear() çağırır.

Diğer modüller app.py'den hiçbir şey import etmemelidir (döngüsel import olur).
"""

import importlib
import importlib.util
import os
import secrets

from flask import (Flask, abort, current_app, flash, g, redirect,
                   render_template, request, session, url_for)
from werkzeug.exceptions import HTTPException, NotFound

import database

# modül adı: (Blueprint değişkeni, menünün ve yönlendirmelerin kullandığı endpoint'ler)
MODULLER = {
    "auth": ("auth_bp", ("auth.giris", "auth.kayit", "auth.cikis")),
    "teacher": ("teacher_bp", ("teacher.panel", "teacher.profil")),
    "student": ("student_bp", ("student.panel", "student.ogretmen_listesi")),
}

# Blueprint adı: girebilecek rol. Bu bölümlerdeki bütün sayfalar korunur.
KORUMALI_BOLUMLER = {
    "teacher": database.ROL_OGRETMEN,
    "student": database.ROL_OGRENCI,
}

PANELLER = {
    database.ROL_OGRETMEN: "teacher.panel",
    database.ROL_OGRENCI: "student.panel",
}

# rol: menüde sırayla görünecek (başlık, endpoint) çiftleri. None: giriş yapmamış.
MENULER = {
    None: (("Giriş Yap", "auth.giris"), ("Kayıt Ol", "auth.kayit")),
    database.ROL_OGRETMEN: (
        ("Panelim", "teacher.panel"),
        ("Profilim", "teacher.profil"),
        ("Çıkış", "auth.cikis"),
    ),
    database.ROL_OGRENCI: (
        ("Öğretmen Bul", "student.ogretmen_listesi"),
        ("Randevularım", "student.panel"),
        ("Çıkış", "auth.cikis"),
    ),
}

DURUM_ADLARI = {
    database.DURUM_BEKLEMEDE: "Beklemede",
    database.DURUM_ONAYLANDI: "Onaylandı",
    database.DURUM_REDDEDILDI: "Reddedildi",
    database.DURUM_IPTAL: "İptal edildi",
}

HATA_MESAJLARI = {
    403: ("Bu sayfaya erişiminiz yok", "Bu bölüm başka bir kullanıcı rolüne ait."),
    404: ("Sayfa bulunamadı", "Aradığınız sayfa yok ya da taşınmış."),
    500: ("Bir sorun oluştu", "İşlem tamamlanamadı. Lütfen tekrar deneyin."),
}
GENEL_HATA = ("İstek işlenemedi", "Gönderilen istek geçerli değil.")


def create_app(ayarlar=None):
    """Uygulamayı kurup döndürür.

    ayarlar: testlerde varsayılanların yerine geçecek değerler. Örnek:
        create_app({"TESTING": True, "VERITABANI": "gecici.db"})
    """
    app = Flask(__name__)
    app.config.from_mapping(
        VERITABANI=str(database.VARSAYILAN_VERITABANI),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    app.config.update(ayarlar or {})
    if not app.config["SECRET_KEY"]:
        app.config["SECRET_KEY"] = gizli_anahtar_al()

    database.veritabani_olustur(app.config["VERITABANI"])
    app.teardown_appcontext(database.baglanti_kapat)

    app.before_request(oturumdaki_kullaniciyi_yukle)
    app.before_request(erisimi_denetle)
    app.context_processor(sablon_degiskenleri)
    app.add_template_filter(durum_adi)
    app.register_error_handler(HTTPException, hata_sayfasi)
    # Adreste SQLite'ın tutamayacağı kadar büyük id varsa kayıt zaten yoktur.
    app.register_error_handler(OverflowError, lambda _: hata_sayfasi(NotFound()))
    app.add_url_rule("/", "ana_sayfa", ana_sayfa)

    modulleri_bagla(app)
    return app


def gizli_anahtar_al(klasor=database.VERI_KLASORU):
    """Oturum çerezlerini imzalayan anahtarı okur, ilk çalıştırmada üretir."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    dosya = klasor / "gizli_anahtar.txt"
    if not dosya.exists():
        klasor.mkdir(parents=True, exist_ok=True)
        dosya.write_text(secrets.token_hex(32), encoding="utf-8")
    return dosya.read_text(encoding="utf-8").strip()


def modulleri_bagla(app, moduller=None):
    """Var olan modüllerin Blueprint'lerini kaydeder, eksikleri uyarıyla bildirir."""
    for modul_adi, (degisken, endpointler) in (moduller or MODULLER).items():
        if importlib.util.find_spec(modul_adi) is None:
            app.logger.warning("%s.py henüz yok, bu bölüm devre dışı.", modul_adi)
            continue
        modul = importlib.import_module(modul_adi)
        if not hasattr(modul, degisken):
            raise RuntimeError(
                f"{modul_adi}.py içinde '{degisken}' adlı Blueprint bulunamadı."
            )
        app.register_blueprint(getattr(modul, degisken))
        for endpoint in endpointler:
            if endpoint not in app.view_functions:
                app.logger.warning(
                    "%s.py içinde '%s' sayfası yok, menüde görünmeyecek.",
                    modul_adi, endpoint,
                )


# --- Erişim denetimi -------------------------------------------------------

def oturumdaki_kullaniciyi_yukle():
    """Giriş yapan kullanıcıyı g.kullanici'ya koyar (giriş yoksa None)."""
    g.kullanici = None
    if request.endpoint == "static" or "kullanici_id" not in session:
        return
    kullanici = database.kullanici_getir(session["kullanici_id"])
    if kullanici is None or kullanici["rol"] != session.get("rol"):
        # Örneğin veritabanı sıfırlandı, tarayıcıda eski oturum kaldı.
        session.clear()
        return
    g.kullanici = kullanici


def erisimi_denetle():
    """Korumalı bölümlere giriş yapmamış ya da yanlış roldeki kişiyi almaz."""
    gereken_rol = KORUMALI_BOLUMLER.get(request.blueprint)
    if gereken_rol is None:
        return None
    if g.kullanici is None:
        flash("Bu sayfa için giriş yapmalısınız.", "uyari")
        return redirect(url_for(var_olan_endpoint("auth.giris")))
    if g.kullanici["rol"] != gereken_rol:
        abort(403)
    return None


def var_olan_endpoint(endpoint):
    """Endpoint kayıtlıysa kendisini, değilse ana sayfayı döndürür."""
    return endpoint if endpoint in current_app.view_functions else "ana_sayfa"


# --- Sayfalar ve şablonlar -------------------------------------------------

def ana_sayfa():
    """Giriş yapanı paneline yönlendirir, diğerlerine karşılama gösterir."""
    if g.kullanici is not None:
        hedef = var_olan_endpoint(PANELLER[g.kullanici["rol"]])
        if hedef != "ana_sayfa":
            return redirect(url_for(hedef))
    return render_template("base.html")


def hata_sayfasi(hata):
    """HTTP hatalarını ortak tasarımla ve Türkçe gösterir."""
    baslik, aciklama = HATA_MESAJLARI.get(hata.code, GENEL_HATA)
    sayfa = render_template("base.html", hata_kodu=hata.code,
                            hata_basligi=baslik, hata_aciklamasi=aciklama)
    return sayfa, hata.code


def sablon_degiskenleri():
    """Bütün şablonlarda kullanılabilen değişkenler: kullanici, menu."""
    kullanici = g.get("kullanici")
    rol = kullanici["rol"] if kullanici is not None else None
    menu = [
        {"baslik": baslik, "adres": url_for(endpoint),
         "aktif": request.endpoint == endpoint}
        for baslik, endpoint in MENULER[rol]
        if var_olan_endpoint(endpoint) == endpoint
    ]
    return {"kullanici": kullanici, "menu": menu}


def durum_adi(durum):
    """Şablonda {{ randevu.durum|durum_adi }}: "onaylandi" -> "Onaylandı"."""
    return DURUM_ADLARI.get(durum, durum)


if __name__ == "__main__":
    create_app().run()
