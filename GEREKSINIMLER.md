# Gereksinim Listesi

Özel Ders Randevu Sistemi'nin test edilecek gereksinimleri. Her gereksinim tek başına denenebilir. Uygulamanın kurulumu için `KURULUM.md`, kullanımı için `KULLANIM.md` dosyasına bakınız.

Testlere boş veritabanıyla başlamak için uygulamayı durdurun, `instance` klasörünü silin ve uygulamayı yeniden başlatın.

## Genel bilgiler

- Kullanıcılar iki rolden birine sahiptir: **öğretmen** ya da **öğrenci**.
- Randevu durumları: **Beklemede**, **Onaylandı**, **Reddedildi**, **İptal edildi**.
- Tarihler `YYYY-AA-GG` (örnek: 2026-12-20), saatler `SS:DD` (örnek: 14:00) biçimindedir.
- Uygulama ödeme işlemi içermez. Öğretmenin saatlik ücreti yalnızca bilgi amaçlı gösterilir.

---

## 1. Üyelik ve giriş

**G1. Rol seçimi**
Kayıt olurken öğretmen ya da öğrenci rolü seçilir. Giriş yapan kullanıcı kendi rolünün paneline yönlendirilir.

**G2. Aynı e-postayla ikinci kayıt reddedilir**
Kayıtlı bir e-postayla tekrar kayıt olunmaya çalışıldığında kayıt yapılmaz ve "Bu e-posta adresi zaten kayıtlı." mesajı gösterilir. E-posta karşılaştırmasında büyük/küçük harf farkı gözetilmez (`ali@ornek.com` ile `ALI@ornek.com` aynı sayılır).

**G3. Şifre en az 6 karakter olmalıdır**
6 karakterden kısa şifreyle kayıt yapılmaz ve "Şifre en az 6 karakter olmalıdır." mesajı gösterilir. 6 karakterlik şifre kabul edilir.

**G4. Boş ya da hatalı alanla kayıt yapılamaz**
Ad ya da e-posta boş bırakıldığında (yalnızca boşluk girildiğinde de) kayıt yapılmaz ("Ad boş bırakılamaz.", "E-posta boş bırakılamaz."). `ad@alan.uzanti` biçiminde olmayan e-posta reddedilir ("Geçerli bir e-posta adresi girin."). Hatalı gönderimde yazılan ad, e-posta ve rol formda korunur.

**G4a. Hatalı bilgiyle giriş yapılamaz**
Kayıtlı olmayan e-posta ya da yanlış şifreyle giriş yapılmaz ve "E-posta veya şifre hatalı." mesajı gösterilir. Doğru bilgilerle giriş yapan kullanıcı "Hoş geldiniz, ..." mesajıyla kendi paneline yönlendirilir.

**G5. Giriş yapmamış kişi panellere giremez**
Giriş yapmadan öğretmen ya da öğrenci sayfalarının adresi açıldığında giriş sayfasına yönlendirilir ve "Bu sayfa için giriş yapmalısınız." uyarısı gösterilir.

**G6. Kullanıcı başka rolün sayfalarına giremez**
Öğrenci öğretmen sayfalarını, öğretmen öğrenci sayfalarını açtığında "Bu sayfaya erişiminiz yok" hata sayfası (403) gösterilir.

**G7. Çıkış**
Çıkış yapan kullanıcı "Çıkış yaptınız." mesajıyla giriş sayfasına yönlendirilir ve artık panellere giremez (G5 geçerli olur).

## 2. Öğretmen tarafı

**G8. Profil düzenleme**
Öğretmen branşını ve saatlik ücretini kaydedebilir.
- Branş listeden seçilir (Almanca, Biyoloji, Coğrafya, Fizik, İngilizce, Kimya, Matematik, Müzik, Tarih, Türkçe, Yazılım). Seçilmezse "Listeden bir branş seçin." mesajı gösterilir.
- Saatlik ücret 1 ile 10000 TL arasında tam sayı olmalıdır. 0, negatif, ondalıklı ya da 10000'den büyük değerler "Saatlik ücret 1 ile 10000 TL arasında tam sayı olmalıdır." mesajıyla reddedilir.
- Başarılı kayıtta "Profil kaydedildi." mesajı gösterilir.

**G9. Müsait saat ekleme**
Öğretmen tarih ve saat seçerek müsait saat ekleyebilir ("Müsait saat eklendi.").
- Dersler bir saat sürer ve saat başında başlar: 08:00 ile 21:00 arası seçilebilir.
- Geçmiş bir tarih veya saat eklenemez ("Geçmiş bir tarih veya saat eklenemez.").
- Profil (branş) doldurulmadan saat eklenemez ("Saat eklemeden önce profilinizi doldurun.").

**G10. Aynı müsait saat iki kez eklenemez**
Öğretmen aynı tarih ve saati ikinci kez eklemek istediğinde "Bu saati daha önce eklediniz." mesajı gösterilir.

**G11. Randevu onaylama ve reddetme**
Öğretmen kendisine gelen "Beklemede" durumundaki randevuyu onaylayabilir ("Randevu onaylandı.") ya da reddedebilir ("Randevu reddedildi."). Durum öğrencinin "Randevularım" sayfasında da güncellenir.
- Yalnızca "Beklemede" durumundaki randevular yanıtlanabilir ("Yalnızca bekleyen randevular yanıtlanabilir.").
- Saati geçmiş randevu onaylanamaz ("Saati geçmiş randevu onaylanamaz.").
- Öğretmen başka bir öğretmenin randevusunu yanıtlayamaz ("Randevu bulunamadı.").

## 3. Öğrenci tarafı

**G12. Öğretmenleri branşa göre arama**
Öğrenci "Öğretmen Bul" sayfasında branşa göre arama yapabilir.
- Arama kutusu boşsa bütün öğretmenler listelenir.
- Branşın bir kısmı yazılarak arama yapılabilir: "mat" araması "Matematik" branşını bulur.
- Büyük/küçük harf ve Türkçe i/İ/ı farkı gözetilmez: "ing" ve "İNG" aramaları "İngilizce" branşını bulur.
- Sonuç yoksa "... branşında öğretmen bulunamadı." yazısı gösterilir.

**G13. Öğretmen bilgilerinin gösterilmesi**
Listede öğretmenin adı, branşı ve saatlik ücreti görünür. Öğretmenin e-postası ve şifresi görünmez.

**G14. Yalnızca boş ve gelecekteki saatler listelenir**
Bir öğretmenin "Boş saatleri gör" listesinde:
- Geçmiş tarih ve saatler görünmez.
- "Beklemede" ya da "Onaylandı" durumunda randevusu olan saatler görünmez.

**G15. Randevu alma**
Öğrenci boş bir saate "Randevu Al" butonuyla randevu alabilir. Randevu "Beklemede" durumunda oluşur, "Randevu isteğiniz öğretmene gönderildi. Onay bekleniyor." mesajı gösterilir ve öğrenci "Randevularım" sayfasına yönlendirilir.

**G16. Dolu saate ikinci randevu alınamaz**
Bir saatte "Beklemede" ya da "Onaylandı" durumunda randevu varken, başka bir öğrenci aynı öğretmenin aynı saatine randevu alamaz. "Bu saat dolu, lütfen başka bir saat seçin." mesajı gösterilir.

**G17. Geçmiş tarihe randevu alınamaz**
Geçmiş bir tarih ya da saate randevu alınmak istendiğinde (örneğin sayfa açıkken saat geçtiyse) randevu oluşmaz ve "Geçmiş bir tarihe randevu alınamaz." mesajı gösterilir.

**G18. Öğretmenin eklemediği saate randevu alınamaz**
Öğretmenin müsait saat olarak eklemediği bir saate randevu alınamaz. "Öğretmenin böyle bir müsait saati yok." mesajı gösterilir.

**G19. Randevularım**
Öğrenci "Randevularım" sayfasında kendi randevularını tarih sırasıyla görür: öğretmen, branş, tarih, saat ve durum. Başka öğrencilerin randevuları görünmez.

## 4. Randevu iptali

**G20. 24 saat veya daha fazla varken iptal edilebilir**
Derse 24 saat veya daha fazla varken (tam 24 saat kala dahil) öğrenci "İptal Et" butonuyla randevusunu iptal edebilir. Onay sorusundan sonra randevunun durumu "İptal edildi" olur ve "Randevunuz iptal edildi." mesajı gösterilir.

**G21. 24 saatten az kaldıysa iptal edilemez**
Derse 24 saatten az kaldıysa randevu iptal edilmez ve "Derse 24 saatten az kaldığı için randevu iptal edilemez." uyarısı gösterilir. Randevunun durumu değişmez.

**G22. İptal butonu yalnızca aktif randevularda görünür**
"İptal Et" butonu yalnızca "Beklemede" ve "Onaylandı" durumundaki randevularda görünür; "Reddedildi" ve "İptal edildi" durumundakilerde görünmez.

**G23. Öğrenci başkasının randevusunu iptal edemez**
Öğrenci, başka bir öğrenciye ait randevunun iptal adresine istek gönderdiğinde "Sayfa bulunamadı" (404) sayfası gösterilir ve randevu değişmez.

**G24. İptal edilen ya da reddedilen randevunun saati yeniden boşa çıkar**
Bir randevu iptal edildiğinde ya da öğretmen tarafından reddedildiğinde o saat yeniden "Boş saatler" listesinde görünür ve başka bir öğrenci o saate randevu alabilir.