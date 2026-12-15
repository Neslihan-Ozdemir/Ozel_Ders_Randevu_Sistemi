# Kullanım Kılavuzu

Özel Ders Randevu Sistemi, öğretmenlerle öğrencileri buluşturan bir web uygulamasıdır. Öğretmenler branşlarını ve müsait saatlerini paylaşır. Öğrenciler uygun öğretmeni bulur ve boş bir saate randevu alır.

Uygulamanın kurulumu ve başlatılması için `KURULUM.md` dosyasına bakın. Uygulama çalışırken tarayıcıda <http://127.0.0.1:5000> adresini açın.

## 1. Kayıt olma

1. Üst menüden **Kayıt Ol**'a tıklayın.
2. **Ad Soyad**, **E-posta** ve **Şifre** alanlarını doldurun.
3. **Rol** listesinden **Öğretmen** ya da **Öğrenci** seçin. Rol daha sonra değiştirilemez.
4. **Kayıt Ol** butonuna tıklayın.

Kayıt başarılıysa giriş sayfasına yönlendirilirsiniz ve "Kayıt başarılı. Şimdi giriş yapabilirsiniz." mesajı görünür.

Kayıt kuralları:

| Kural | Kural bozulursa görülen mesaj |
|---|---|
| Ad boş bırakılamaz | Ad boş bırakılamaz. |
| E-posta boş bırakılamaz ve `ad@alan.com` biçiminde olmalıdır | Geçerli bir e-posta adresi girin. |
| Aynı e-posta ile ikinci kez kayıt olunamaz (büyük/küçük harf fark etmez) | Bu e-posta adresi zaten kayıtlı. |
| Şifre en az 6 karakter olmalıdır | Şifre en az 6 karakter olmalıdır. |
| Rol öğretmen ya da öğrenci olmalıdır | Rol öğretmen veya öğrenci olmalıdır. |

Hatalı gönderimde yazdığınız ad, e-posta ve rol korunur. Güvenlik nedeniyle şifreyi yeniden yazmanız gerekir.

## 2. Giriş yapma

1. Üst menüden **Giriş Yap**'a tıklayın.
2. Kayıt olduğunuz **E-posta** ve **Şifre** bilgilerini yazın.
3. **Giriş Yap** butonuna tıklayın.

Giriş başarılıysa "Hoş geldiniz, ..." mesajı görünür ve rolünüze ait panele yönlendirilirsiniz. Sağ üstte adınız ve rolünüz yazar.

E-posta ya da şifre yanlışsa "E-posta veya şifre hatalı." mesajı görünür. Güvenlik nedeniyle hangisinin yanlış olduğu söylenmez.

## 3. Roller ve sayfalar

Her kullanıcı yalnızca kendi rolünün sayfalarını kullanabilir. Üst menü rolünüze göre değişir.

| Rol | Menü | Yapılabilecekler |
|---|---|---|
| Öğretmen | Panelim, Profilim, Çıkış | Profil (branş, saatlik ücret) düzenleme, müsait saat ekleme, gelen randevuları onaylama veya reddetme |
| Öğrenci | Öğretmen Bul, Randevularım, Çıkış | Öğretmenleri branşa göre arama, boş bir saate randevu alma, randevuları görme ve iptal etme |

Erişim kuralları:

- Giriş yapmadan bir panelin adresini açarsanız giriş sayfasına yönlendirilirsiniz ve "Bu sayfa için giriş yapmalısınız." uyarısı görünür.
- Öğrenci öğretmen sayfalarını, öğretmen öğrenci sayfalarını açarsa "Bu sayfaya erişiminiz yok" sayfası görünür.
- Giriş yapmışken Giriş veya Kayıt sayfasını açarsanız kendi panelinize yönlendirilirsiniz.

## 4. Temel kullanım adımları

**Öğretmen**

1. Öğretmen olarak kayıt olun ve giriş yapın.
2. **Profilim** sayfasından branşınızı ve saatlik ücretinizi kaydedin.
3. **Panelim** sayfasından müsait olduğunuz tarih ve saatleri ekleyin.
4. Öğrencilerden gelen randevuları **Panelim** sayfasında onaylayın veya reddedin.

**Öğrenci**

1. Öğrenci olarak kayıt olun ve giriş yapın.
2. **Öğretmen Bul** sayfasında branş yazarak öğretmen arayın.
3. Öğretmenin boş saatlerinden birini seçip randevu alın. Geçmiş bir saate ya da dolu bir saate randevu alınamaz.
4. **Randevularım** sayfasından randevunuzun durumunu (Beklemede, Onaylandı, Reddedildi, İptal edildi) takip edin.
5. Gerekirse randevunuzu iptal edin. İptal, derse 24 saatten fazla varken yapılabilir.

## 5. Çıkış yapma

Üst menüden **Çıkış**'a tıklayın. Oturumunuz kapanır, "Çıkış yaptınız." mesajı görünür ve giriş sayfasına yönlendirilirsiniz. Çıkıştan sonra panellere yeniden girmek için tekrar giriş yapmanız gerekir.

Ortak bir bilgisayar kullanıyorsanız işiniz bitince mutlaka çıkış yapın.

## İlgili belgeler

- `KURULUM.md`: Uygulamanın kurulumu ve başlatılması
- `GEREKSINIMLER.md`: Test edilecek gereksinimlerin listesi
