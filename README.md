# GolMail

**Gmail gelen kutunu terminalden takip et.** Yeni posta geldiğinde seçtiğin marş çalsın. Beklediğin bir kelime geçtiğinde göndereni ve konuyu ekranın üstünde gör.

[Kurulum](#kurulum) · [Otomatik başlatma](#otomatik-başlatma) · [Kelime uyarısı](#kelime-uyarısı) · [Kısayollar](#kısayollar) · [Geliştirme](#geliştirme) · [Lisans](#lisans)

![GolMail giriş ekranında ASCII logo, kar taneleri ve topa vuran futbolcu](docs/golmail-login.png)

## Nasıl çalışır?

GolMail açıldığında son **15 iletiyi** en yeniden en eskiye sıralar. İlk kontrolde ses çalmaz. Terminal açık kaldığı sürece yaklaşık **15 saniyede bir** Gmail’i kontrol eder. Aynı kontrolde birkaç ileti gelirse seçtiğin parçayı bir kez çalar.

| Özellik | Kullanım |
| --- | --- |
| Tam ekran gelen kutusu | Göndereni, konuyu, bağlantı durumunu ve son kontrol saatini tek ekranda gör. |
| MP3 bildirimi | Uygulama açıkken ses dosyası ekle, parçalar arasında geçiş yap ve seçimini dinle. |
| Kelime uyarısı | Yeni postanın konusunda veya metninde geçen bir ifadeyi izle. Eşleşince 10 saniyelik kırmızı bir bildirim gör. |
| Salt okunur erişim | GolMail iletileri IMAP üzerinden kontrol ederken okundu durumunu değiştirmez. |
| Yeniden bağlanma | Bağlantı kesilirse GolMail yeniden dener. Beklerken terminali kullanmaya devam edebilirsin. |
| Terminal oturumu | Desteklenen Linux sistemlerinde aynı terminalden tekrar açtığında otomatik giriş yapar. |

![GolMail tam ekran gelen kutusu, bağlantı durumu ve son kontrol saati](docs/inbox.png)

## Kurulum

Python 3.11 veya üzeri, internet bağlantısı ve en az **44 sütun × 13 satırlık** bir terminal gerekir. Konu satırlarını daha rahat okumak için 80 × 24 veya daha büyük bir pencere kullan.

Proje dizininde aşağıdaki komutları çalıştır.

**Linux ve macOS**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python tracker.py
```

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tracker.py
```

Sonraki açılışlarda yalnızca son komutu çalıştırman yeterli. Arayüz için Blessed, ses için pygame-ce kullanılır.

### Gmail ile giriş

1. Google hesabında iki adımlı doğrulamayı etkinleştir.
2. [Google Uygulama Şifreleri](https://myaccount.google.com/apppasswords) sayfasında GolMail için bir şifre oluştur.
3. Giriş ekranında Gmail adresini yazıp **Enter** tuşuna bas.
4. Google’ın oluşturduğu 16 haneli uygulama şifresini gir ve **Enter** ile bağlan. Normal hesap şifreni kullanma.

Uygulama şifresi seçeneği bazı kurum hesaplarında veya hesap koruma ayarlarında görünmeyebilir. Ayrıntılar için [Google’ın Türkçe yardım sayfasına](https://support.google.com/accounts/answer/185833?hl=tr) bak.

## Otomatik başlatma

GolMail’i bilgisayarında bir kez çalıştırıp giriş ekranını gördükten sonra, proje klasöründe aşağıdaki **etkinleştirme** komutunu bir kez çalıştır. Sonraki masaüstü oturumlarında GolMail kendi terminal penceresinde açılır. Yönetici yetkisi gerekmez.

| Sistem | Etkinleştir | Kaldır |
| --- | --- | --- |
| Linux ve macOS | `.venv/bin/python autostart.py install` | `.venv/bin/python autostart.py uninstall` |
| Windows PowerShell | `.\.venv\Scripts\python.exe autostart.py install` | `.\.venv\Scripts\python.exe autostart.py uninstall` |

Sanal ortamın adı `venv` ise komutlarda `.venv` yerine `venv` kullan. Ortam zaten etkinse tüm sistemlerde `python autostart.py install` yeterlidir.

> **Otomatik başlatma Gmail’e giriş yapmaz.** Başlangıç kaydında Gmail adresi veya şifre tutulmaz. Yeniden başlatmadan sonra yeni terminalde giriş yapman gerekir. GolMail’i kapatırsan tekrar açılana kadar posta kontrolleri durur.

- **Linux** — XDG otomatik başlatmayı destekleyen grafik masaüstünde `~/.config/autostart/golmail.desktop` kullanılır. Tanımlıysa `XDG_CONFIG_HOME` geçerlidir. Önce `xdg-terminal-exec`, başarısız olursa `x-terminal-emulator` kullanılır. İkisi de kurulu değilse terminali masaüstü seçer.
- **macOS** — `~/Library/LaunchAgents/com.golmail.tracker.plist` `GolMail.command` dosyasını bu dosya türü için seçilen varsayılan uygulamayla açar.
- **Windows** — Geçerli kullanıcının `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` anahtarına `GolMail` kaydı eklenir. Konsol uygulamasını Windows’un varsayılan terminali açar.

Kurulum komutu mevcut kaydı günceller. Projeyi veya sanal ortamı taşırsan yeni konumdan tekrar çalıştır. Projeyi silmeden önce kaldırma komutunu kullan. Depoyu indirmek tek başına cihazın başlangıç ayarlarını değiştirmez.

## Kelime uyarısı

Gelen kutusunda **Ctrl+I** tuşlarına bas, `test` yaz ve **Enter** ile kaydet. Aşağıdaki örnekte yeni iletinin konusunda `test` geçtiği için GolMail, göndereni ve konuyu kırmızı başlığın altında gösteriyor.

![Test kelimesiyle eşleşen ileti için kırmızı bildirim ve gönderen bilgisi](docs/keyword-alert.png)

- Bir seferde en fazla 64 karakterlik tek kelime veya ifade izlenir. Arama büyük ve küçük harf ayrımı yapmaz. Örneğin `ödeme`, `ödemeler` içinde de eşleşir.
- Önce konu kontrol edilir. Gerekirse GolMail iletinin tamamını belleğe alır ve düz metni, düz metin yoksa HTML içeriğini inceler. Dosya eklerinin içinde arama yapmaz.
- Yalnızca yeni iletiler taranır. Aynı kontrolde birden fazla eşleşme varsa en yeni eşleşme gösterilir. Yeni posta geldiğinde kelime eşleşmese de seçili parça çalar.
- Uyarıyı kapatmak için **Ctrl+I** ile alanı aç, metni sil ve **Enter** tuşuna bas. Uygulamadan çıkınca kelime silinir.

## Bildirim sesi

MP3 dosyalarını [mp3/](mp3/) klasörüne yerleştir. GolMail bu klasörü ve proje kökünü iki saniyede bir tarar. Açılışta sıralamadaki ilk parçayı seçer. **←** ve **→** ile yaptığın seçim hemen geçerli olur. **P** ile dinleyip **S** ile durdurabilirsin.

Ses dosyası yoksa gelen kutusu ve kelime uyarıları çalışmaya devam eder. Listede yalnızca `.mp3` dosyaları görünür.

![Bildirim sesi olarak Trabzonspor marşının seçildiği gelen kutusu](docs/sound-selection.png)

## Kısayollar

| Ekran | Tuş | İşlev |
| --- | --- | --- |
| Giriş | Tab / Enter | Alan değiştir / ilerle veya giriş yap |
| Gelen kutusu | ↑ / ↓ | İletiler arasında kaydır |
| Gelen kutusu | ← / → | Önceki veya sonraki MP3’ü seç |
| Gelen kutusu | P / S | Seçili parçayı çal / durdur |
| Gelen kutusu | Ctrl+I veya Tab | Kelime alanını aç |
| Kelime alanı | Enter / Esc | Değişikliği kaydet / iptal et |
| Gelen kutusu | L | Kayıtlı oturumu sil ve giriş ekranına dön |
| Gelen kutusu | Q veya Esc | Uygulamayı kapat ve desteklenen sistemlerde oturumu koru |

## Oturum ve gizlilik

GolMail, Gmail’e TLS üzerinden bağlanır. Linux’ta `libkeyutils` kullanılabiliyorsa ilk başarılı eşitlemeden sonra e-posta adresini ve uygulama şifresini çekirdeğin oturum anahtarlığında en fazla **12 saat** tutar. Başka bir terminal oturumunda yeniden giriş gerekir. Anahtarlık desteği yoksa her açılışta giriş ekranı gösterilir.

Terminali kapattıktan sonra kayıt süresi dolana kadar bellekte kalabilir. Aynı sistem kullanıcısı olarak çalışan başka süreçler bu kayda erişebilir. **Paylaşılan bilgisayarda çıkmadan önce L tuşuyla oturumu kapat.**

## Geliştirme

Posta kuralları ve uygulama katmanı dış bağdaştırıcıları içe aktarmaz. Terminal, kullanıcı girişlerini uygulamaya iletir. `tracker.py` Gmail, oturum ve ses bağdaştırıcılarını bağlar. Testlerde aynı arayüzlere uyan sahte nesneler kullanılabilir.

| Konum | Sorumluluk |
| --- | --- |
| [autostart.py](autostart.py) | Kullanıcıya özel otomatik başlatma kaydını kurar veya kaldırır. |
| [tracker.py](tracker.py) | Bağdaştırıcıları bir araya getirir ve terminali başlatır. |
| [domain.py](golmail/domain.py) | Yeni iletileri belirler ve anahtar kelimeyi eşleştirir. |
| [ports.py](golmail/ports.py) | Posta kutusu, oturum ve ses arayüzlerini tanımlar. |
| [application.py](golmail/application.py) | Posta kontrollerini, yeniden bağlantıyı, doğrulanan oturumun kaydını ve bildirimleri yönetir. |
| [gmail.py](golmail/adapters/gmail.py) | IMAP bağlantısını, ileti başlıklarını ve MIME gövdelerini işler. |
| [audio.py](golmail/adapters/audio.py) | MP3 dosyalarını bulur ve çalar. |
| [session.py](golmail/adapters/session.py) | Linux anahtarlığında oturum kaydını yönetir. |
| [terminal/](golmail/adapters/terminal/) | Blessed ekranlarını ve klavye girişlerini yönetir. |
| [animations/](golmail/adapters/terminal/animations/) | Giriş ekranındaki kar ve futbolcu animasyonlarını çizer. |
| [tests/](tests/) | Posta, kelime, oturum ve arayüz davranışlarını sınar. |

Sanal ortam etkin durumdayken çevrimdışı testleri çalıştır.

```bash
python -m unittest -v
```

## Lisans

GolMail’in kaynak kodu ve belgeleri [GNU Genel Kamu Lisansı, sürüm 3](LICENSE) (`GPL-3.0-only`) kapsamında sunulur. Müzik dosyaları bu lisansın dışındadır. Bu dosyaları paylaşmadan önce ilgili hak sahiplerinin dağıtım koşullarını kontrol et.

© 2026 Mercan Ölçek
