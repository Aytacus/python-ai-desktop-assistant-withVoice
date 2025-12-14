# AI Sesli Asistan

Doğal dil komutları kullanarak uygulamaları açabilen, YouTube videoları oyatabilen, web'de gezinebilen ve bilgisayarınızı kontrol edebilen Python tabanlı sesli kontrollü bir AI asistanı.

## Özellikler

- Türkçe dil desteği ile sesli tanıma
- Yüklü uygulamaları ve oyunları başlatma
- YouTube'da video ve müzik oynatma
- Web arama ve Vikipedi sorguları
- Sistem kontrolü (bilgisayarı kapatma)
- Kalıcı tarayıcı oturumları ile kayıtlı giriş bilgileri
- Groq Cloud kullanarak AI destekli komut yorumlama
- Modern PyQt6 arayüzü
- Otomatik mesaj temizleme (60 saniyelik saklama)

## Gereksinimler

- Python 3.8 veya üzeri
- Groq API Anahtarı (Groq Cloud'dan)
- Brave Browser (önerilen) veya Chrome
- Ses girişi için mikrofon

## Kurulum

1. Bu depoyu klonlayın veya indirin

2. Gerekli bağımlılıkları yükleyin:
```bash
pip install PyQt6 SpeechRecognition groq python-dotenv selenium webdriver-manager pygetwindow
```

3. Proje kök dizininde bir `.env` dosyası oluşturun:
```
GROQ_API_KEY=buraya_groq_api_anahtarınızı_yazın
```

## Groq API Anahtarınızı Alma

1. [Groq Cloud](https://console.groq.com) adresini ziyaret edin
2. Hesabınıza kaydolun veya giriş yapın
3. API Anahtarları bölümüne gidin
4. Yeni bir API anahtarı oluşturun
5. Anahtarı kopyalayın ve `.env` dosyanıza yapıştırın

## Önemli Kurulum Adımları

### Chrome Profil Yapılandırması

Uygulama, `ChromeProfile` klasöründe kalıcı bir tarayıcı profili oluşturur. Bu, YouTube işlevselliği için kritik öneme sahiptir:

1. Uygulamayı bir kez çalıştırın
2. Tarayıcı açıldığında, Gmail/Google hesabınıza manuel olarak giriş yapın
3. Giriş işlemini tamamlayın
4. Tarayıcıyı kapatın
5. Kimlik bilgileriniz artık `ChromeProfile` klasöründe kaydedildi

**Neden gerekli:** YouTube, kimliği doğrulanmamış oturumlar için yaklaşık 42 saniye sonra oynatmayı engeller. Bir kez giriş yaparak, oturumunuz uygulama yeniden başlatmalarında kalıcı olur ve kesintisiz müzik ve video oynatımına olanak tanır.

### Tarayıcı Yapılandırması

Uygulama varsayılan olarak Brave Browser kullanacak şekilde yapılandırılmıştır. Brave, varsayılan konumda (`C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe`) yüklü değilse, Chrome'a geri döner.

**Öneri:** Optimum performans ve gizlilik özellikleri için Brave Browser yükleyin.

### Dosya Yolları Yapılandırması

Uygulama, yüklü uygulamalar için birden fazla dizini tarar:

- Başlat Menüsü programları
- Masaüstü kısayolları
- Ek sürücüler (D:\, E:\)
- Yaygın oyun kurulum klasörleri (Games, Oyunlar, SteamLibrary, XboxGames, Program Files)

**Önemli:** `main.py` dosyasındaki `sistem_dosyalarini_indeksle()` fonksiyonunu gözden geçirin ve yolları sistem yapılandırmanıza göre ayarlayın:
```python
ek_suruculer = [r'D:\\', r'E:\\']  
oyun_klasorleri = ["Games", "Oyunlar", "SteamLibrary", "XboxGames", "Program Files", "Program Files (x86)"]
```

## Kullanım

1. Uygulamayı çalıştırın:
```bash
python main.py
```

2. Sesli tanımayı etkinleştirmek için "Başlat" düğmesine tıklayın

3. Türkçe komutlar verin:
   - "Notepad aç" - Not Defteri'ni açar
   - "GTA oyna" - Yüklüyse GTA'yı başlatır
   - "YouTube'da şarkı adı çal" - YouTube'da müzik oynatır
   - "Atatürk hakkında bilgi" - Web'de bilgi arar
   - "Bilgisayarı kapat" - Bilgisayarı kapatır

4. Sesli tanımayı devre dışı bırakmak için "Durdur"a tıklayın

## Nasıl Çalışır

### AI Komut İşleme

Uygulama, sesli komutları yorumlamak ve uygun fonksiyonlara yönlendirmek için Groq Cloud'un LLaMA 3.3 70B modelini kullanır:

1. **Uygulama Modu**: Yüklü programları ve oyunları başlatır
2. **YouTube Modu**: YouTube'da video ve müzik oynatır
3. **Web Modu**: Google veya Vikipedi'de arama yapar
4. **Sistem Modu**: Bilgisayar işlevlerini kontrol eder

### Sesli Tanıma

- Google Speech Recognition API kullanır
- Türkçe dil (tr-TR) için yapılandırılmıştır
- 3 saniyelik zaman aşımı ile sürekli dinleme
- 5 saniyelik ifade süresi sınırı

### Tarayıcı Otomasyonu

- Tarayıcı kontrolü için Selenium WebDriver
- Kesintiye uğramamak için arka planda minimize çalışma
- Otomatik ChromeDriver yönetimi
- Sorunsuz otomasyon için anti-algılama önlemleri

## Arayüz

- Modern koyu tema UI
- Gerçek zamanlı durum güncellemeleri
- Otomatik temizleme ile mesaj günlüğü
- Renk kodlu mesaj türleri (Sistem, Sen, AI)
- Kolay kontrol için büyük başlat/durdur düğmesi

## Sorun Giderme

### Tarayıcı Sorunları

- Brave veya Chrome'un düzgün yüklendiğinden emin olun
- ChromeDriver'ın tarayıcı sürümünüzle uyumlu olduğunu kontrol edin
- ChromeProfile klasörünün yazma izinlerine sahip olduğunu doğrulayın

### Sesli Tanıma Sorunları

- Mikrofon izinlerini kontrol edin
- İstikrarlı internet bağlantısı sağlayın (Google Speech Recognition için gerekli)
- Net konuşun ve arka plan gürültüsünden kaçının

### Uygulama Başlatma Hataları

- Uygulama kısayollarının taranan dizinlerde mevcut olduğunu doğrulayın
- Yapılandırmadaki dosya yollarını kontrol edin
- Uygulama isimlerinin Başlat Menüsü'ndekilerle eşleştiğinden emin olun

### YouTube Oynatma Sorunları

- Kurulumda açıklandığı gibi Gmail giriş işlemini tamamlayın
- Sorunlar devam ederse ChromeProfile klasörünü temizleyin ve tekrar giriş yapın
- İnternet bağlantınızı kontrol edin

## Güvenlik Notları

- API anahtarları `.env` dosyasında saklanır (bu dosyayı güvende tutun)
- ChromeProfile klasörü hassas tarayıcı verileri içerir (paylaşmayın)
- Uygulama mikrofon erişimi gerektirir
- Tarayıcı otomasyonu bazı web sitelerinde güvenlik uyarılarını tetikleyebilir

## Bağımlılıklar

- PyQt6: GUI framework
- SpeechRecognition: Ses girişi işleme
- Groq: AI model API istemcisi
- python-dotenv: Ortam değişkeni yönetimi
- Selenium: Tarayıcı otomasyonu
- webdriver-manager: Otomatik sürücü yönetimi
- pygetwindow: Pencere yönetimi

## Lisans

Bu proje MIT Lisansı altında lisanslanmıştır.





