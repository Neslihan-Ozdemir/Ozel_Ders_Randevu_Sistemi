# Kurulum Kılavuzu

Özel Ders Randevu Sistemi'ni kendi bilgisayarınızda çalıştırmak için adımları sırayla uygulayın. İnternet yalnızca 4. adımda gerekir.

## 1. Python'u kontrol edin

Python **3.9 veya üzeri** gerekir. Terminalde (Windows'ta Başlat > "cmd" > Komut İstemi) çalıştırın:

| Windows | macOS / Linux |
|---|---|
| `py --version` | `python3 --version` |

Sürüm görünmüyorsa Python'u <https://www.python.org/downloads/> adresinden kurun. Windows'ta kurulum ekranındaki **"Add python.exe to PATH"** kutusunu işaretleyin, sonra terminali kapatıp yeniden açın.

SQLite, Python ile birlikte gelir; ayrıca kurulmaz.

## 2. Proje klasörüne girin

Zip dosyasını bir klasöre çıkarın (zip'in içinden çalıştırmayın). Terminalde `app.py` dosyasının bulunduğu klasöre geçin:

```
cd "C:\Users\kullanici\Desktop\proje"
```

Yolu kendi klasörünüze göre değiştirin. Proje başka bir sürücüdeyse Komut İstemi'nde `cd /d "D:\proje"` yazın.

## 3. Sanal ortam oluşturun ve etkinleştirin

**Windows (Komut İstemi):**

```
py -m venv venv
venv\Scripts\activate.bat
```

**Windows (PowerShell):**

```
py -m venv venv
venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```
python3 -m venv venv
source venv/bin/activate
```

Satırın başında `(venv)` yazısı görünüyorsa ortam etkindir. Terminali her yeniden açtığınızda etkinleştirme komutunu tekrar çalıştırın.

## 4. Kütüphaneleri yükleyin

Bundan sonraki komutlar bütün işletim sistemlerinde aynıdır.

```
python -m pip install -r requirements.txt
```

## 5. Veritabanını oluşturun

```
python database.py
```

`Veritabanı hazır: ...` yazısı görünmelidir. Veriler `instance/ozel_ders.db` dosyasında tutulur. Komutu tekrar çalıştırmak var olan verileri silmez. Bu adımı atlarsanız uygulama ilk açılışta veritabanını kendisi oluşturur.

## 6. Uygulamayı başlatın

```
python app.py
```

`Running on http://127.0.0.1:5000` satırı görünmelidir. "This is a development server" uyarısı normaldir.

## 7. Tarayıcıdan açın

Terminali **kapatmadan** şu adrese gidin: <http://127.0.0.1:5000>

Uygulamayı durdurmak için terminalde `Ctrl + C` tuşlarına basın.

## Verileri sıfırlama

Testlere boş veritabanıyla başlamak için uygulamayı durdurun, `instance` klasörünü silin ve uygulamayı yeniden başlatın. Bütün kullanıcılar ve randevular silinir.

## Sık karşılaşılan hatalar

| Belirti | Çözüm |
|---|---|
| `'py' is not recognized` / `'py' ... tanınmıyor` | `py` yerine `python` yazın. O da çalışmıyorsa 1. adımdaki gibi Python'u PATH seçeneğiyle kurun. |
| `python` yazınca Microsoft Store açılıyor | Sanal ortam etkin değildir. 3. adımdaki etkinleştirme komutunu çalıştırın. |
| PowerShell: `running scripts is disabled on this system` | `Set-ExecutionPolicy -Scope Process Bypass` komutunu çalıştırıp etkinleştirmeyi tekrarlayın. Ayar yalnızca o pencere için geçerlidir. Komut İstemi de kullanabilirsiniz. |
| `No module named 'flask'` | Satır başında `(venv)` olduğunu kontrol edin, sonra 4. adımı tekrarlayın. |
| `can't open file 'app.py'` ya da `requirements.txt` bulunamadı | Yanlış klasördesiniz. 2. adımdaki gibi `app.py` dosyasının olduğu klasöre geçin. |
| `Address already in use` ya da 5000 numaralı kapı (port) hatası | Kapı başka bir programda. `python -m flask --app app run --port 5001` ile başlatıp <http://127.0.0.1:5001> adresini açın. |
| `auth.py henüz yok, bu bölüm devre dışı` | Adı geçen `.py` dosyası eksik. Zip dosyasını yeniden, eksiksiz çıkarın. |
| `database is locked` | Veritabanı dosyası başka bir programda (örneğin DB Browser) açık. O programı kapatın. |
| `no such column` | Veritabanı eski bir sürümden kalmış. "Verileri sıfırlama" bölümünü uygulayın. |
| Tarayıcıda "Siteye ulaşılamıyor" | Uygulamanın çalıştığı terminal kapanmış olabilir. 6. adımı tekrarlayın; adresin `https` değil `http` ile başladığını kontrol edin. |
