import sys
import os
import json
import shutil
import time
import difflib
import pygetwindow as gw
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QPushButton, QLabel, QTextEdit)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont
import speech_recognition as sr
from groq import Groq
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

load_dotenv()

def sistem_dosyalarini_indeksle():
    dosya_listesi = {}
    
    
    ek_suruculer = [r'D:\\', r'E:\\']
    oyun_klasorleri = ["Games", "Oyunlar", "SteamLibrary", "XboxGames", "Program Files", "Program Files (x86)"]
    
    paths = [
        os.path.join(os.getenv('APPDATA'), r'Microsoft\Windows\Start Menu\Programs'),
        r'C:\ProgramData\Microsoft\Windows\Start Menu\Programs',
        os.path.join(os.getenv('USERPROFILE'), 'Desktop'),
        os.path.join(os.getenv('PUBLIC'), 'Desktop')
    ]

    for surucu in ek_suruculer:
        if os.path.exists(surucu):
            for k in oyun_klasorleri:
                yol = os.path.join(surucu, k)
                if os.path.exists(yol):
                    paths.append(yol)
    
    ignore = ["uninstall", "kaldır", "yardım", "help", "readme", "url", "web", "setup", "install", "vcredist", "framework", "update", "configure"]

    for path in paths:
        if os.path.exists(path):
            try:
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if file.lower().endswith(('.lnk', '.exe')):
                            isim = file.lower().replace(".lnk", "").replace(".exe", "")
                            if not any(x in isim for x in ignore):
                                dosya_listesi[isim] = os.path.join(root, file)
            except: pass
            
    return dosya_listesi

class TarayiciYonetimi:
    def __init__(self):
        self.driver = None
        self.profil_yolu = os.path.join(os.getcwd(), "ChromeProfile")

    def saglik_kontrolu(self):
        if self.driver is not None:
            try:
                self.driver.title
            except WebDriverException:
                self.driver = None

    def pencere_ayarla(self, mod="max"):
        if self.driver:
            try:
                if mod == "max": self.driver.maximize_window()
                elif mod == "min": self.driver.minimize_window()
            except: pass

    def baslat(self, arka_plan=False):
        self.saglik_kontrolu()

        if self.driver is None:
            options = webdriver.ChromeOptions()
            options.add_experimental_option("detach", True)
            options.add_argument(f"user-data-dir={self.profil_yolu}")
            
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            options.add_argument("--disable-notifications")
            options.add_argument("--log-level=3")
            options.add_argument("--autoplay-policy=no-user-gesture-required")

            if not arka_plan:
                options.add_argument("--start-maximized")

            brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
            if os.path.exists(brave_path):
                options.binary_location = brave_path
            
            try:
                self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
                self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                if arka_plan:
                    self.pencere_ayarla("min")
            except Exception as e:
                pass
        else:
            if not arka_plan:
                self.pencere_ayarla("max")
                try: self.driver.switch_to.window(self.driver.current_window_handle)
                except: pass

    def youtube_oynat(self, sorgu):
        try: aktif = gw.getActiveWindow()
        except: aktif = None

        self.baslat(arka_plan=True)
        try:
            url = f"https://www.youtube.com/results?search_query={sorgu}"
            self.driver.get(url)
            self.pencere_ayarla("min")
            
            if aktif: 
                try: aktif.activate()
                except: pass
            
            wait = WebDriverWait(self.driver, 5)
            video = wait.until(EC.element_to_be_clickable((By.ID, "video-title")))
            video.click()
            return True
        except: return False

    def siteye_git(self, url):
        try: aktif = gw.getActiveWindow()
        except: aktif = None

        self.baslat(arka_plan=True)
        try:
            self.driver.get(url)
            self.pencere_ayarla("min")
            
            if aktif:
                try: aktif.activate()
                except: pass
            return True
        except:
            self.driver = None
            self.baslat(arka_plan=True)
            self.driver.get(url)
            return True



class SurekliDinlemeThread(QThread):
    metin_yakalandi = pyqtSignal(str)
    durum_degisti = pyqtSignal(str)
    def __init__(self):
        super().__init__()
        self.calisiyor = True
        self.recognizer = sr.Recognizer()
    def run(self):
        while self.calisiyor:
            try:
                with sr.Microphone() as source:
                    self.durum_degisti.emit("Dinliyorum...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=5)
                    self.durum_degisti.emit("Anlaşılıyor...")
                    text = self.recognizer.recognize_google(audio, language="tr-TR").lower()
                    if text:
                        self.metin_yakalandi.emit(text)
                        time.sleep(1)
            except: pass
    def durdur(self): self.calisiyor = False

class ModernAsistan(QMainWindow):
    def __init__(self):
        super().__init__()
        self.api_key = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=self.api_key)
        self.tarayici = TarayiciYonetimi()
        self.dosya_indeksi = sistem_dosyalarini_indeksle()
        
        self.dinleme_thread = None
        self.aktif_mi = False
        
        self.sistem_durumu_mesaji = '<span style="color:#b2bec3; font-weight:bold;">Sistem:</span> Sistem Başlatılmaya Hazır'
        self.ai_mesaj_listesi = []
        
        self.temizleyici = QTimer()
        self.temizleyici.timeout.connect(self.eski_mesajlari_sil)
        self.temizleyici.start(1000)

        self.ayarlar()
        self.arayuz_olustur()

    def ayarlar(self):
        self.setWindowTitle("AI Asistan")
        self.setFixedSize(400, 650)
        self.setStyleSheet("QMainWindow { background-color: #2d3436; } QLabel { color: #dfe6e9; } QTextEdit { background-color: #353b48; color: #f5f6fa; }")

    def arayuz_olustur(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        self.durum_lbl = QLabel("Sistem Başlatılmaya Hazır")
        self.durum_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.durum_lbl.setFont(QFont("Segoe UI", 24))
        layout.addWidget(self.durum_lbl)
        
        self.log_txt = QTextEdit()
        self.log_txt.setReadOnly(True)
        layout.addWidget(self.log_txt)
        
        self.btn = QPushButton("Başlat")
        self.btn.setFixedHeight(70)
        self.btn.clicked.connect(self.buton_toggle)
        self.btn.setStyleSheet("background-color: #00b894; color: white;")
        layout.addWidget(self.btn)
        
        self.ekrani_guncelle()

    def log_yaz(self, mesaj, kim="Sistem"):
        renk = "#b2bec3" if kim == "Sistem" else "#74b9ff" if kim == "Sen" else "#55efc4"
        formatli_mesaj = f'<span style="color:{renk}; font-weight:bold;">{kim}:</span> {mesaj}'
        
        if kim == "Sistem":
            self.sistem_durumu_mesaji = formatli_mesaj
        else:
            self.ai_mesaj_listesi.append({
                "html": formatli_mesaj,
                "zaman": time.time()
            })
        self.ekrani_guncelle()

    def eski_mesajlari_sil(self):
        su_an = time.time()
        yeni_liste = []
        degisti = False
        
        for m in self.ai_mesaj_listesi:
            if su_an - m["zaman"] < 60:
                yeni_liste.append(m)
            else:
                degisti = True
        
        if degisti:
            self.ai_mesaj_listesi = yeni_liste
            self.ekrani_guncelle()

    def ekrani_guncelle(self):
        tam_metin = self.sistem_durumu_mesaji + "<br>"
        for m in self.ai_mesaj_listesi:
            tam_metin += m["html"] + "<br>"
        self.log_txt.setHtml(tam_metin)

    def buton_toggle(self):
        if self.aktif_mi: self.durdur()
        else: self.baslat()

    def baslat(self):
        self.aktif_mi = True
        self.btn.setText("Durdur")
        self.btn.setStyleSheet("background-color: #d63031; color: white;")
        
        self.durum_guncelle("Sistem Çalışıyor...")
        self.dinleme_thread = SurekliDinlemeThread()
        self.dinleme_thread.metin_yakalandi.connect(self.ai_analiz)
        self.dinleme_thread.durum_degisti.connect(self.durum_guncelle)
        self.dinleme_thread.start()
        self.log_yaz("Sistem aktif hale getirildi.", "Sistem")

    def durdur(self):
        self.aktif_mi = False
        self.durum_guncelle("Sistem Başlatılmaya Hazır")
        self.log_yaz("Sistem durduruldu.", "Sistem")
        self.btn.setText("Başlat")
        self.btn.setStyleSheet("background-color: #00b894; color: white;")
        QApplication.processEvents()

        if self.dinleme_thread:
            if self.dinleme_thread.isRunning():
                self.dinleme_thread.terminate() 
                self.dinleme_thread.wait() 
            self.dinleme_thread = None

    def durum_guncelle(self, msg): self.durum_lbl.setText(msg)

    def uygulama_modu(self, sorgu):
        sorgu = sorgu.lower().strip()
        dosya_isimleri = list(self.dosya_indeksi.keys())
        
        try:
            cevap = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": f"Kullanıcı bilgisayarda '{sorgu}' açmak istiyor. Bunun dosya adı ne olabilir? Sadece en olası 1 kelimeyi (uzantısız) ver. Örn: 'Hellblade 2' -> 'hellblade', 'Not defteri' -> 'notepad'. Eğer tarihi/bilgi konusu ise 'WEB' yaz."}],
                max_completion_tokens=10,
                temperature=0
            )
            tahmin = cevap.choices[0].message.content.lower().strip()
        except: tahmin = sorgu

        if "web" in tahmin: return self.web_modu(sorgu, "google")

        sistem_yolu = shutil.which(tahmin)
        if sistem_yolu:
            try: os.startfile(sistem_yolu); return f"{tahmin} açıldı"
            except: pass

        for dosya in dosya_isimleri:
            if tahmin in dosya: 
                try: os.startfile(self.dosya_indeksi[dosya]); return f"{dosya} açıldı"
                except: pass
            if sorgu in dosya: 
                try: os.startfile(self.dosya_indeksi[dosya]); return f"{dosya} açıldı"
                except: pass

        eslesmeler = difflib.get_close_matches(tahmin, dosya_isimleri, n=1, cutoff=0.5)
        if not eslesmeler: eslesmeler = difflib.get_close_matches(sorgu, dosya_isimleri, n=1, cutoff=0.5)
        
        if eslesmeler:
            try: os.startfile(self.dosya_indeksi[eslesmeler[0]]); return f"{eslesmeler[0]} açıldı"
            except: pass
        
        return self.web_modu(sorgu, "google")

    def youtube_modu(self, sorgu):
        self.tarayici.youtube_oynat(sorgu)
        return f"YouTube: {sorgu}"

    def web_modu(self, sorgu, platform="google"):
        if "wikipedia" in platform:
            sorgu_duzgun = sorgu.title().replace(" ", "_")
            url = f"https://tr.wikipedia.org/wiki/{sorgu_duzgun}"
            self.tarayici.siteye_git(url)
        else:
            url = f"https://www.google.com/search?q={sorgu}"
            self.tarayici.siteye_git(url)
        return f"Web: {sorgu}"

    def sistem_modu(self, islem):
        if islem == "kapat": os.system("shutdown /s /t 1")
        return "Sistem kapatılıyor"

    def ai_analiz(self, metin):
        self.durum_guncelle("Düşünüyor...")
        
        sistem_mesaji = """Sen bilgisayar asistanısın.
        GÖREVLER:
        1. 'Uygulama Modu': Bilgisayarda yüklü PROGRAM ve OYUNLAR (Notepad, GTA, Hellblade).
        2. 'Youtube Modu': Müzik, video, klip istekleri.
        3. 'Web Modu': Tarihi olaylar (Kurtuluş Savaşı), kişiler (Atatürk), yemek tarifleri, 'Vikipedi' istekleri.
        4. 'Sistem Modu': Bilgisayarı kapatmak (shutdown).
        5. 'Uyku Modu': Asistanı durdurmak, dinlemeyi bırakmak veya 'kendini kapat' komutları.
        """

        tools = [
            {
                "type": "function", "function": {
                    "name": "uygulama_modu", "description": "Sadece yüklü .exe ve oyunları açar.",
                    "parameters": {"type": "object", "properties": {"sorgu": {"type": "string"}}, "required": ["sorgu"]}
                }
            },
            {
                "type": "function", "function": {
                    "name": "youtube_modu", "description": "Video ve Müzik oynatır.",
                    "parameters": {"type": "object", "properties": {"sorgu": {"type": "string"}}, "required": ["sorgu"]}
                }
            },
            {
                "type": "function", "function": {
                    "name": "web_modu", "description": "Genel bilgi araması ve web siteleri.",
                    "parameters": {
                        "type": "object", 
                        "properties": {
                            "sorgu": {"type": "string"},
                            "platform": {"type": "string", "enum": ["google", "wikipedia"]}
                        }, 
                        "required": ["sorgu"]
                    }
                }
            },
            {
                "type": "function", "function": {
                    "name": "sistem_modu", "description": "PC Kapatma.",
                    "parameters": {"type": "object", "properties": {"islem": {"type": "string"}}, "required": ["islem"]}
                }
            },
            {
                "type": "function", "function": {
                    "name": "uyku_modu", 
                    "description": "Asistanın dinleme özelliğini durdurur.",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            }
        ]

        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": metin}],
                tools=tools,
                tool_choice="auto",
                temperature=0.0
            )

            tool_calls = completion.choices[0].message.tool_calls
            if tool_calls:
                self.durum_guncelle("İşlem Yapılıyor...")
                for tool in tool_calls:
                    fn = tool.function.name
                    args = json.loads(tool.function.arguments)
                    
                    sonuc = ""
                    if fn == "uygulama_modu": sonuc = self.uygulama_modu(args.get("sorgu"))
                    elif fn == "youtube_modu": sonuc = self.youtube_modu(args.get("sorgu"))
                    elif fn == "web_modu": sonuc = self.web_modu(args.get("sorgu"), args.get("platform", "google"))
                    elif fn == "sistem_modu": sonuc = self.sistem_modu(args.get("islem"))
                    
                    elif fn == "uyku_modu": 
                        self.durdur() 
                        sonuc = "Dinleme durduruldu."
                    
                    self.log_yaz(sonuc, "AI")
            else:
                self.durum_guncelle("Anlaşılamadı")

        except Exception as e:
            self.log_yaz(f"Hata: {str(e)}", "Sistem")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = ModernAsistan()
    win.show()
    sys.exit(app.exec())