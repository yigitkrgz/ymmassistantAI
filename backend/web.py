import os
import shutil
import uuid
import sqlite3
import threading
import time
import smtplib
import secrets
import hmac
from datetime import datetime, timedelta
from flask import Flask, render_template, request, send_file, redirect, url_for, session
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

from ymm_motor import rapor_olustur, belge_sorgula, genel_mevzuat_sor, teklif_sozlesme_hazirla

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__, template_folder="../templates", static_folder="../static")

def _env_bool(ad, varsayilan=False):
    deger = os.getenv(ad)
    if deger is None:
        return varsayilan
    return deger.strip().lower() in {"1", "true", "yes", "on"}


FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "").strip()
if (
    not FLASK_SECRET_KEY
    or FLASK_SECRET_KEY.startswith("CHANGE_ME")
    or len(FLASK_SECRET_KEY) < 32
):
    raise RuntimeError(
        "FLASK_SECRET_KEY eksik veya güvensiz. .env.example dosyasını .env olarak "
        "kopyalayıp en az 32 karakterlik güçlü ve rastgele bir değer belirleyin."
    )

app.secret_key = FLASK_SECRET_KEY
app.config.update(
    SESSION_COOKIE_SECURE=_env_bool("COOKIE_SECURE", False),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=int(os.getenv("MAX_UPLOAD_MB", "50")) * 1024 * 1024,
)

FRAME_ANCESTORS = os.getenv(
    "FRAME_ANCESTORS",
    "'self' https://ykrgz.dev https://www.ykrgz.dev",
).strip()

@app.after_request
def guvenlik_basliklari(response):
    # YMM paneli yalnızca izin verilen origin'lerde iframe olarak çalışabilir.
    response.headers.pop("X-Frame-Options", None)
    response.headers["Content-Security-Policy"] = f"frame-ancestors {FRAME_ANCESTORS}"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response

UPLOAD_BASE_FOLDER = os.path.join(BASE_DIR, "uploads")
OUTPUTS_FOLDER = os.path.join(BASE_DIR, "outputs")
BACKUPS_FOLDER = os.path.join(BASE_DIR, "backups")
SAMPLE_REPORTS_DIR = os.path.join(BASE_DIR, "sample_reports")
DB_PATH = os.path.join(BASE_DIR, "ymm_veritabani.db")

os.makedirs(UPLOAD_BASE_FOLDER, exist_ok=True)
os.makedirs(OUTPUTS_FOLDER, exist_ok=True)
os.makedirs(BACKUPS_FOLDER, exist_ok=True)
os.makedirs(SAMPLE_REPORTS_DIR, exist_ok=True)

def guest_mi():
    return session.get("role") == "guest"

def _sifre_hashli_mi(deger):
    if not deger:
        return False
    return deger.startswith(("scrypt:", "pbkdf2:"))

def _rol_temizle(rol):
    return rol if rol in {"staff", "guest"} else "staff"


def csrf_token():
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def guvenlik_kontrolu():
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        beklenen = session.get("_csrf_token", "")
        gelen = request.form.get("_csrf_token", "") or request.headers.get("X-CSRF-Token", "")
        if not beklenen or not gelen or not hmac.compare_digest(beklenen, gelen):
            return "Geçersiz veya eksik CSRF token.", 400

    izinli_yollar = {"login", "static"}
    if request.endpoint not in izinli_yollar and "role" not in session:
        return redirect(url_for("login"))

    # Portfolyoda paylaşılan demo hesabı yalnızca görüntüleme yapabilir.
    if guest_mi() and request.method not in {"GET", "HEAD", "OPTIONS"}:
        return "Demo hesabı salt okunurdur; bu işlem kapalıdır.", 403

def log_islem(kullanici, islem, detay):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        tarih = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        c.execute("INSERT INTO sistem_loglari (tarih, kullanici, islem, detay) VALUES (?, ?, ?, ?)", (tarih, kullanici, islem, detay))
        c.execute("SELECT id, tarih FROM sistem_loglari")
        tum_loglar = c.fetchall()
        otuz_gun_once = datetime.now() - timedelta(days=30)
        silinecek_idler = []
        for row in tum_loglar:
            try:
                log_tarihi = datetime.strptime(row[1], "%d.%m.%Y %H:%M:%S")
                if log_tarihi < otuz_gun_once:
                    silinecek_idler.append((row[0],))
            except Exception:
                pass
        if silinecek_idler:
            c.executemany("DELETE FROM sistem_loglari WHERE id=?", silinecek_idler)
        conn.commit()
        conn.close()
    except Exception:
        pass

def mail_gonder(baslik, icerik, g_mail, g_sifre, h_mail):
    try:
        from email.mime.text import MIMEText
        msg = MIMEText(icerik, "plain", "utf-8")
        msg["Subject"] = f"🔔 YMM Hatırlatıcı: {baslik}"
        msg["From"] = g_mail
        msg["To"] = h_mail
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(g_mail, g_sifre)
        server.sendmail(g_mail, h_mail, msg.as_string())
        server.quit()
        return True
    except Exception:
        return False

def hatirlatici_motoru():
    while True:
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT gonderici_mail, gonderici_sifre, hedef_mail FROM mail_ayarlari WHERE id=1")
            ayarlar = c.fetchone()
            if ayarlar and ayarlar[0] and ayarlar[1] and ayarlar[2]:
                c.execute("SELECT id, firma_adi, baslik, tarih_saat, aciklama FROM takvim WHERE mail_atildi = 0")
                etkinlikler = c.fetchall()
                simdi = datetime.now()
                for e in etkinlikler:
                    try:
                        etkinlik_tarihi = datetime.strptime(e[3], "%Y-%m-%dT%H:%M")
                        fark = etkinlik_tarihi - simdi
                        if timedelta(hours=0) <= fark <= timedelta(hours=24) or etkinlik_tarihi <= simdi:
                            icerik = f"Merhaba,\n\nYaklaşan bir görev: {e[2]}\nFirma: {e[1]}\nTarih: {e[3]}\nNot: {e[4]}"
                            if mail_gonder(e[2], icerik, ayarlar[0], ayarlar[1], ayarlar[2]):
                                c.execute("UPDATE takvim SET mail_atildi = 1 WHERE id = ?", (e[0],))
                                conn.commit()
                    except ValueError:
                        continue
            conn.close()
        except Exception:
            pass
        time.sleep(60)

threading.Thread(target=hatirlatici_motoru, daemon=True).start()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('PRAGMA journal_mode=WAL;')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS raporlar (id INTEGER PRIMARY KEY AUTOINCREMENT, firma TEXT, donem TEXT, rapor_turu TEXT, dosya_yolu TEXT, tarih TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS mukellefler (id INTEGER PRIMARY KEY AUTOINCREMENT, unvan TEXT, vergi_dairesi TEXT, vergi_no TEXT, adres TEXT, telefon TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS ayarlar (id INTEGER PRIMARY KEY, ymm_adi TEXT, ymm_oda TEXT, ymm_sicil TEXT, ymm_muhur TEXT, ymm_adres TEXT, ymm_tel TEXT, api_key TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS takvim (id INTEGER PRIMARY KEY AUTOINCREMENT, mukellef_id INTEGER, baslik TEXT, tarih_saat TEXT, aciklama TEXT, mail_atildi INTEGER DEFAULT 0)''')
    c.execute('''CREATE TABLE IF NOT EXISTS mail_ayarlari (id INTEGER PRIMARY KEY, gonderici_mail TEXT, gonderici_sifre TEXT, hedef_mail TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS sistem_loglari (id INTEGER PRIMARY KEY AUTOINCREMENT, tarih TEXT, kullanici TEXT, islem TEXT, detay TEXT)''')
    c.execute("""CREATE TABLE IF NOT EXISTS kullanicilar (id INTEGER PRIMARY KEY AUTOINCREMENT, isim TEXT, kullanici_adi TEXT, sifre TEXT, role TEXT DEFAULT 'staff')""")

    sutunlar = [
        ("mukellefler", "anlasma_durumu", "INTEGER DEFAULT 0"),
        ("mukellefler", "adres", "TEXT"),
        ("mukellefler", "telefon", "TEXT"),
        ("ayarlar", "admin_user", "TEXT"),
        ("ayarlar", "admin_pass", "TEXT"),
        ("takvim", "firma_adi", "TEXT"),
        ("raporlar", "yildizli", "INTEGER DEFAULT 0"),
        ("raporlar", "durum", "TEXT DEFAULT 'Taslak'"),
        ("kullanicilar", "role", "TEXT DEFAULT 'staff'")
    ]
    for tablo, sutun, tur in sutunlar:
        try:
            c.execute(f"ALTER TABLE {tablo} ADD COLUMN {sutun} {tur}")
        except sqlite3.OperationalError:
            pass

    c.execute("SELECT id, admin_user, admin_pass FROM ayarlar WHERE id=1")
    admin_kaydi = c.fetchone()

    # İlk kurulumda admin bilgileri yalnızca .env üzerinden alınır.
    if not admin_kaydi:
        ilk_admin_user = os.getenv("INITIAL_ADMIN_USER", "").strip()
        ilk_admin_sifresi = os.getenv("INITIAL_ADMIN_PASSWORD", "")
        if (
            not ilk_admin_user
            or ilk_admin_user.startswith("CHANGE_ME")
            or not ilk_admin_sifresi
            or ilk_admin_sifresi.startswith("CHANGE_ME")
            or len(ilk_admin_sifresi) < 8
        ):
            conn.close()
            raise RuntimeError(
                "İlk kurulum için gerçek bir INITIAL_ADMIN_USER ve en az 8 karakterlik "
                "INITIAL_ADMIN_PASSWORD .env dosyasında tanımlı olmalıdır."
            )
        c.execute(
            "INSERT INTO ayarlar (id, ymm_adi, admin_user, admin_pass) VALUES (1, 'Yönetici', ?, ?)",
            (ilk_admin_user, generate_password_hash(ilk_admin_sifresi)),
        )
    elif not (admin_kaydi[1] or "").strip() or not (admin_kaydi[2] or "").strip():
        # Çok eski/eksik veritabanlarında boş admin alanlarını güvenli şekilde tamamla.
        ilk_admin_user = os.getenv("INITIAL_ADMIN_USER", "").strip()
        ilk_admin_sifresi = os.getenv("INITIAL_ADMIN_PASSWORD", "")
        if (
            not ilk_admin_user
            or ilk_admin_user.startswith("CHANGE_ME")
            or not ilk_admin_sifresi
            or ilk_admin_sifresi.startswith("CHANGE_ME")
            or len(ilk_admin_sifresi) < 8
        ):
            conn.close()
            raise RuntimeError(
                "Mevcut veritabanındaki admin bilgileri eksik. Geçici olarak gerçek bir "
                "INITIAL_ADMIN_USER ve en az 8 karakterlik INITIAL_ADMIN_PASSWORD tanımlayın."
            )
        c.execute(
            "UPDATE ayarlar SET admin_user=?, admin_pass=? WHERE id=1",
            (ilk_admin_user, generate_password_hash(ilk_admin_sifresi)),
        )

    # Eski düz-metin şifreleri ilk açılışta otomatik olarak hash'e çevir.
    c.execute("SELECT admin_pass FROM ayarlar WHERE id=1")
    admin_satiri = c.fetchone()
    if admin_satiri and admin_satiri[0] and not _sifre_hashli_mi(admin_satiri[0]):
        c.execute(
            "UPDATE ayarlar SET admin_pass=? WHERE id=1",
            (generate_password_hash(admin_satiri[0]),)
        )

    c.execute("SELECT id, sifre FROM kullanicilar")
    for kullanici_id, mevcut_sifre in c.fetchall():
        if mevcut_sifre and not _sifre_hashli_mi(mevcut_sifre):
            c.execute(
                "UPDATE kullanicilar SET sifre=? WHERE id=?",
                (generate_password_hash(mevcut_sifre), kullanici_id)
            )

    # Mevcut portfolyo demo hesabını otomatik olarak salt-okunur role geçir.
    c.execute("UPDATE kullanicilar SET role='guest' WHERE lower(kullanici_adi)='misafir'")

    c.execute("SELECT COUNT(*) FROM mail_ayarlari")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO mail_ayarlari VALUES (1, '', '', '')")
        
    conn.commit()
    conn.close()

init_db()

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        kadi = request.form.get("kullanici_adi")
        sifre = request.form.get("sifre")
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT admin_user, admin_pass, ymm_adi FROM ayarlar WHERE id=1")
        kayit = c.fetchone()
        db_user = kayit[0] if kayit else ""
        db_pass_hash = kayit[1] if kayit else ""
        ymm_adi = kayit[2] if kayit and kayit[2] else "Yönetici"

        normal_admin = bool(
            kadi == db_user
            and db_pass_hash
            and check_password_hash(db_pass_hash, sifre or "")
        )
        if normal_admin:
            session.clear()
            session["role"] = "admin"
            session["kullanici_adi"] = f"{ymm_adi} (Yönetici)"
            log_islem(session["kullanici_adi"], "Sisteme Giriş", "Yönetici yetkisiyle oturum açıldı.")
            conn.close()
            return redirect(url_for("ana_sayfa"))

        c.execute(
            "SELECT id, isim, sifre, role FROM kullanicilar WHERE kullanici_adi=?",
            (kadi,)
        )
        personel = c.fetchone()
        conn.close()

        if personel and check_password_hash(personel[2], sifre or ""):
            rol = _rol_temizle(personel[3])
            session.clear()
            session["role"] = rol
            session["kullanici_adi"] = personel[1]
            if rol != "guest":
                log_islem(session["kullanici_adi"], "Sisteme Giriş", "Çalışan yetkisiyle oturum açıldı.")
            return redirect(url_for("ana_sayfa"))

        return render_template("login.html", hata="Hatalı kullanıcı adı veya şifre!")
    return render_template("login.html")

@app.route("/logout")
def logout():
    isim = session.get("kullanici_adi", "Bilinmeyen")
    if not guest_mi():
        log_islem(isim, "Çıkış İşlemi", "Sistemden güvenli çıkış yapıldı.")
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
def ana_sayfa():
    if "role" not in session: return redirect(url_for("login"))
    if guest_mi():
        # Demo hesabına gerçek mükellef/rapor/log/ayar verisi asla gösterilmez.
        mukellefler = []
        ayarlar = ("Demo", "", "", "", "", "", "", "")
        durum_sayilari = {}
        aylik_veriler = [0] * 12
        tur_isimleri = []
        tur_sayilari = []
        ist_rapor = 0
        ist_toplanti = 0
        sistem_loglari = []
        sablonlar = []
        mevcut_yedekler = []
    else:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, unvan, vergi_dairesi, vergi_no, anlasma_durumu, adres, telefon FROM mukellefler ORDER BY unvan ASC")
        mukellefler = c.fetchall()
        c.execute("SELECT ymm_adi, ymm_oda, ymm_sicil, ymm_muhur, ymm_adres, ymm_tel, admin_user FROM ayarlar WHERE id=1")
        ayar_satiri = c.fetchone() or ("", "", "", "", "", "", "")
        # API anahtarı template context'ine hiç gönderilmez.
        ayarlar = (*ayar_satiri[:6], "", ayar_satiri[6])
        c.execute("SELECT durum, COUNT(*) FROM raporlar GROUP BY durum")
        durum_sayilari = dict(c.fetchall())
        c.execute("SELECT tarih FROM raporlar")
        tarihler = c.fetchall()
        aylik_veriler = [0] * 12
        for t in tarihler:
            if t[0]:
                try: aylik_veriler[int(t[0].split('.')[1])-1] += 1
                except: pass
        c.execute("SELECT rapor_turu, COUNT(*) FROM raporlar GROUP BY rapor_turu")
        turler = c.fetchall()
        tur_isimleri = [t[0].split(' (')[0] for t in turler]
        tur_sayilari = [t[1] for t in turler]
        c.execute("SELECT COUNT(*) FROM raporlar")
        ist_rapor = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM takvim WHERE tarih_saat >= ?", (datetime.now().strftime("%Y-%m-%dT%H:%M"),))
        ist_toplanti = c.fetchone()[0]
        c.execute("SELECT tarih, kullanici, islem, detay FROM sistem_loglari ORDER BY id DESC LIMIT 15")
        sistem_loglari = c.fetchall()
        conn.close()

        sablonlar = [f for f in os.listdir(SAMPLE_REPORTS_DIR) if f.endswith('.docx')] if os.path.exists(SAMPLE_REPORTS_DIR) else []
        mevcut_yedekler = sorted([f for f in os.listdir(BACKUPS_FOLDER) if f.endswith('.db')], key=lambda x: os.path.getmtime(os.path.join(BACKUPS_FOLDER, x)), reverse=True) if os.path.exists(BACKUPS_FOLDER) else []
        
    return render_template("index.html", mukellefler=mukellefler, ayarlar=ayarlar, role=session["role"], ist_muk=len(mukellefler), anlasilan=sum(1 for m in mukellefler if m[4] == 1), ist_rap=ist_rapor, ist_top=ist_toplanti, mevcut_yedekler=mevcut_yedekler, sablonlar=sablonlar, is_taslak=durum_sayilari.get('Taslak', 0), is_onay=durum_sayilari.get('Onay Bekliyor', 0), is_vergi=durum_sayilari.get('Vergi Dairesinde', 0), is_tamam=durum_sayilari.get('Tamamlandı', 0), aylik_veriler=aylik_veriler, tur_isimleri=tur_isimleri, tur_sayilari=tur_sayilari, sistem_loglari=sistem_loglari)

@app.route("/is-akisi")
def is_akisi():
    if "role" not in session: return redirect(url_for("login"))
    if guest_mi():
        r = []
    else:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("SELECT id, firma, donem, rapor_turu, tarih, durum FROM raporlar ORDER BY id DESC")
        r = c.fetchall()
        conn.close()
    return render_template("is_akisi.html", role=session["role"], taslak=[x for x in r if x[5]=='Taslak' or not x[5]], onay_bekleyen=[x for x in r if x[5]=='Onay Bekliyor'], islemde=[x for x in r if x[5]=='Vergi Dairesinde'], tamamlandi=[x for x in r if x[5]=='Tamamlandı'])

@app.route("/mukellef-havuzu")
def mukellef_havuzu():
    if "role" not in session: return redirect(url_for("login"))
    if guest_mi():
        mukellefler = []
    else:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("SELECT id, unvan, vergi_dairesi, vergi_no, anlasma_durumu, adres, telefon FROM mukellefler ORDER BY unvan ASC")
        mukellefler = c.fetchall()
        conn.close()
    return render_template("mukellef_havuzu.html", mukellefler=mukellefler, toplam=len(mukellefler), anlasilan=sum(1 for m in mukellefler if m[4]==1), anlasilmayan=sum(1 for m in mukellefler if m[4]==2), bekleyen=sum(1 for m in mukellefler if m[4]==0), role=session["role"])

@app.route("/kullanicilar")
def kullanici_yonetimi():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT id, isim, kullanici_adi, role FROM kullanicilar ORDER BY id DESC")
    kullanicilar = c.fetchall()
    conn.close()
    return render_template("kullanicilar.html", role=session["role"], kullanicilar=kullanicilar)

@app.route("/sablonlar")
def sablonlar():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    sablon_listesi = [f for f in os.listdir(SAMPLE_REPORTS_DIR) if f.endswith('.docx')] if os.path.exists(SAMPLE_REPORTS_DIR) else []
    return render_template("sablonlar.html", role=session["role"], sablonlar=sablon_listesi)

@app.route("/sablon-yukle", methods=["POST"])
def sablon_yukle():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    dosyalar = request.files.getlist("sablon_dosyasi")
    for dosya in dosyalar:
        if dosya and dosya.filename.endswith(".docx"):
            dosya.save(os.path.join(SAMPLE_REPORTS_DIR, secure_filename(dosya.filename)))
            log_islem(session.get("kullanici_adi", "Yönetici"), "Şablon Yüklendi", f"Sisteme {dosya.filename} şablonu eklendi.")
    return redirect(url_for("sablonlar"))

@app.route("/sablon-sil/<dosya_adi>", methods=["POST"])
def sablon_sil(dosya_adi):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    yol = os.path.join(SAMPLE_REPORTS_DIR, secure_filename(dosya_adi))
    if os.path.exists(yol):
        os.remove(yol)
        log_islem(session.get("kullanici_adi", "Yönetici"), "Şablon Silindi", f"Sistemden {dosya_adi} şablonu silindi.")
    return redirect(url_for("sablonlar"))

@app.route("/sablon-indir/<dosya_adi>")
def sablon_indir(dosya_adi):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    yol = os.path.join(SAMPLE_REPORTS_DIR, secure_filename(dosya_adi))
    if os.path.exists(yol): return send_file(yol, as_attachment=True)
    return "Bulunamadı.", 404

@app.route("/kullanici-ekle", methods=["POST"])
def kullanici_ekle():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))

    isim = (request.form.get("isim") or "").strip()
    kullanici_adi = (request.form.get("kullanici_adi") or "").strip()
    sifre = request.form.get("sifre") or ""
    rol = _rol_temizle(request.form.get("role"))

    if not isim or not kullanici_adi or not sifre:
        return "İsim, kullanıcı adı ve şifre zorunludur.", 400
    if len(sifre) < 8:
        return "Şifre en az 8 karakter olmalıdır.", 400

    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT 1 FROM kullanicilar WHERE lower(kullanici_adi)=lower(?)", (kullanici_adi,))
    if c.fetchone():
        conn.close()
        return "Bu kullanıcı adı zaten kullanılıyor.", 409

    c.execute(
        "INSERT INTO kullanicilar (isim, kullanici_adi, sifre, role) VALUES (?, ?, ?, ?)",
        (isim, kullanici_adi, generate_password_hash(sifre), rol)
    )
    conn.commit(); conn.close()
    return redirect(url_for("kullanici_yonetimi"))

@app.route("/kullanici-sil/<int:id>", methods=["POST"])
def kullanici_sil(id):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("DELETE FROM kullanicilar WHERE id=?", (id,))
    conn.commit(); conn.close()
    return redirect(url_for("kullanici_yonetimi"))

@app.route("/kullanici-duzenle/<int:id>", methods=["POST"])
def kullanici_duzenle(id):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    rol = _rol_temizle(request.form.get("role"))
    yeni_sifre = request.form.get("sifre") or ""
    if yeni_sifre and len(yeni_sifre) < 8:
        conn.close()
        return "Yeni şifre en az 8 karakter olmalıdır.", 400
    if yeni_sifre:
        c.execute(
            "UPDATE kullanicilar SET isim=?, kullanici_adi=?, sifre=?, role=? WHERE id=?",
            (request.form.get("isim"), request.form.get("kullanici_adi"), generate_password_hash(yeni_sifre), rol, id)
        )
    else:
        c.execute(
            "UPDATE kullanicilar SET isim=?, kullanici_adi=?, role=? WHERE id=?",
            (request.form.get("isim"), request.form.get("kullanici_adi"), rol, id)
        )
    conn.commit(); conn.close()
    return redirect(url_for("kullanici_yonetimi"))

@app.route("/durum-guncelle/<int:id>", methods=["POST"])
def durum_guncelle(id):
    if "role" not in session: return redirect(url_for("login"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("UPDATE raporlar SET durum = ? WHERE id = ?", (request.form.get("durum"), id))
    conn.commit(); conn.close()
    return redirect(url_for("is_akisi"))

@app.route("/rapor-sil/<int:id>", methods=["POST"])
def rapor_sil(id):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT dosya_yolu, firma FROM raporlar WHERE id = ?", (id,))
    kayit = c.fetchone()
    if kayit and os.path.exists(kayit[0]):
        try: os.remove(kayit[0])
        except: pass
    c.execute("DELETE FROM raporlar WHERE id=?", (id,))
    conn.commit(); conn.close()
    return redirect(request.referrer or url_for("is_akisi"))

@app.route("/mukellef-ekle", methods=["POST"])
def mukellef_ekle():
    if "role" not in session: return redirect(url_for("login"))
    if request.form.get("unvan"):
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT INTO mukellefler (unvan, vergi_dairesi, vergi_no, anlasma_durumu, adres, telefon) VALUES (?, ?, ?, 0, ?, ?)", (request.form.get("unvan"), request.form.get("vergi_dairesi"), request.form.get("vergi_no"), request.form.get("adres"), request.form.get("telefon")))
        conn.commit(); conn.close()
    return redirect(request.referrer or url_for("ana_sayfa"))

@app.route("/mukellef-sil/<int:id>", methods=["POST"])
def mukellef_sil(id):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("DELETE FROM mukellefler WHERE id=?", (id,))
    conn.commit(); conn.close()
    return redirect(url_for("mukellef_havuzu"))

@app.route("/mukellef-duzenle/<int:id>", methods=["POST"])
def mukellef_duzenle(id):
    if "role" not in session: return redirect(url_for("login"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("UPDATE mukellefler SET unvan=?, vergi_dairesi=?, vergi_no=?, adres=?, telefon=? WHERE id=?", (request.form.get("unvan"), request.form.get("vergi_dairesi"), request.form.get("vergi_no"), request.form.get("adres"), request.form.get("telefon"), id))
    conn.commit(); conn.close()
    return redirect(url_for("mukellef_havuzu"))

@app.route("/mukellef-anlasma/<int:id>/<int:durum>", methods=["POST"])
def mukellef_anlasma(id, durum):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("UPDATE mukellefler SET anlasma_durumu=? WHERE id=?", (durum, id))
    conn.commit(); conn.close()
    return redirect(url_for("mukellef_havuzu"))

@app.route("/ayarlari-kaydet", methods=["POST"])
def ayarlari_kaydet():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT api_key, admin_pass FROM ayarlar WHERE id=1")
    mevcut = c.fetchone() or ("", "")
    api_key = request.form.get("api_key")
    if api_key is None:
        api_key = mevcut[0]
    yeni_admin_sifresi = request.form.get("admin_pass") or ""
    admin_user = (request.form.get("admin_user") or "").strip()
    if not admin_user:
        conn.close()
        return "Admin kullanıcı adı boş bırakılamaz.", 400
    if yeni_admin_sifresi and len(yeni_admin_sifresi) < 8:
        conn.close()
        return "Yeni admin şifresi en az 8 karakter olmalıdır.", 400

    admin_pass_hash = generate_password_hash(yeni_admin_sifresi) if yeni_admin_sifresi else mevcut[1]
    c.execute(
        "UPDATE ayarlar SET ymm_adi=?, ymm_oda=?, ymm_sicil=?, ymm_muhur=?, ymm_adres=?, ymm_tel=?, api_key=?, admin_user=?, admin_pass=? WHERE id=1",
        (request.form.get("ymm_adi"), request.form.get("ymm_oda"), request.form.get("ymm_sicil"), request.form.get("ymm_muhur"), request.form.get("ymm_adres"), request.form.get("ymm_tel"), api_key, admin_user, admin_pass_hash)
    )
    conn.commit(); conn.close()
    return redirect(url_for("ana_sayfa"))

@app.route("/yedek-al")
def yedek_al():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    yedek_adi = f"YMM_Yedek_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.db"; yedek_yolu = os.path.join(BACKUPS_FOLDER, yedek_adi)
    if os.path.exists(DB_PATH):
        shutil.copy2(DB_PATH, yedek_yolu)
        yedekler = sorted([os.path.join(BACKUPS_FOLDER, f) for f in os.listdir(BACKUPS_FOLDER) if f.endswith('.db')], key=os.path.getmtime)
        while len(yedekler) > 3: os.remove(yedekler[0]); yedekler.pop(0)
        return send_file(yedek_yolu, as_attachment=True, download_name=yedek_adi)
    return "Veritabanı bulunamadı.", 404

@app.route("/yedek-indir/<yedek_adi>")
def yedek_indir(yedek_adi):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    hedef = os.path.join(BACKUPS_FOLDER, secure_filename(yedek_adi))
    if os.path.exists(hedef): return send_file(hedef, as_attachment=True)
    return "Yedek bulunamadı.", 404

@app.route("/geri-yukle/<yedek_adi>", methods=["POST"])
def geri_yukle(yedek_adi):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    hedef = os.path.join(BACKUPS_FOLDER, secure_filename(yedek_adi))
    if os.path.exists(hedef): shutil.copy2(hedef, DB_PATH)
    return redirect(url_for("ana_sayfa"))

@app.route("/sistem-temizle", methods=["POST"])
def sistem_temizle():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT dosya_yolu FROM raporlar WHERE yildizli = 0")
    for row in c.fetchall():
        try:
            if os.path.exists(row[0]): os.remove(row[0])
        except: pass
    c.execute("DELETE FROM raporlar WHERE yildizli = 0"); conn.commit(); conn.close()
    return redirect(url_for("ana_sayfa"))

@app.route("/yildiz-degistir/<int:id>", methods=["POST"])
def yildiz_degistir(id):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT yildizli FROM raporlar WHERE id = ?", (id,))
    row = c.fetchone()
    if row: c.execute("UPDATE raporlar SET yildizli = ? WHERE id = ?", (1 if row[0] == 0 else 0, id)); conn.commit()
    conn.close()
    return redirect(url_for("gecmis_raporlar"))

@app.route("/rapor-olustur", methods=["POST"])
def rapor_olustur_web():
    if "role" not in session: return "Yetkisiz erişim", 401
    
    rapor_turu = request.form.get("rapor_turu")
    manuel_rapor_turu = request.form.get("manuel_rapor_turu")
    manuel_sablon_dosyasi = request.files.get("manuel_sablon_dosyasi")
    
    firma_girdisi = request.form.get("firma_girdisi") 
    donem = request.form.get("donem")
    ozel_bilgi = request.form.get("ozel_bilgi")
    dosyalar = request.files.getlist("dosyalar")

    if rapor_turu == "manuel" and manuel_rapor_turu:
        safe_name = secure_filename(manuel_rapor_turu)
        if not safe_name.endswith('.docx'): safe_name += '.docx'
        sablon_yolu = os.path.join(SAMPLE_REPORTS_DIR, safe_name)
        
        if manuel_sablon_dosyasi and manuel_sablon_dosyasi.filename.endswith('.docx'):
            manuel_sablon_dosyasi.save(sablon_yolu)
        elif not os.path.exists(sablon_yolu):
            from docx import Document
            doc = Document()
            doc.add_heading(f'{manuel_rapor_turu.upper()} ÖRNEK RAPORU', 0)
            doc.add_paragraph('Bu dosya sistem tarafindan otomatik olusturulmustur.')
            doc.save(sablon_yolu)
            
        rapor_turu = safe_name 

    if not firma_girdisi: return "Hata: Mükellef bilgisi girilmedi.", 400
        
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT unvan, vergi_dairesi, vergi_no FROM mukellefler WHERE unvan=?", (firma_girdisi,))
    mukellef = c.fetchone()
    c.execute("SELECT ymm_adi, ymm_oda, ymm_sicil, ymm_muhur, ymm_adres, ymm_tel, api_key FROM ayarlar WHERE id=1")
    ayarlar = c.fetchone()
    conn.close()
    
    f_unv, vd, vn = (mukellef[0], mukellef[1], mukellef[2]) if mukellef else (firma_girdisi, "Manuel Giriş", "Manuel Giriş")
    islem_id = str(uuid.uuid4()); kullanici_upload_klasoru = os.path.join(UPLOAD_BASE_FOLDER, islem_id)
    os.makedirs(kullanici_upload_klasoru, exist_ok=True)
    
    try:
        for f in dosyalar:
            if f.filename: f.save(os.path.join(kullanici_upload_klasoru, secure_filename(f.filename)))
                
        w_dosya = rapor_olustur(rapor_turu, f_unv, donem, ozel_bilgi, kullanici_upload_klasoru, vd, vn, ayarlar[0:6], ayarlar[6])
        if w_dosya.startswith("Hata"): return w_dosya, 400
        w_dosya = os.path.abspath(w_dosya)
        
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        kaydedilecek_tur_adi = str(rapor_turu).replace(".docx", "").replace("_", " ")
        c.execute("INSERT INTO raporlar (firma, donem, rapor_turu, dosya_yolu, tarih, yildizli, durum) VALUES (?, ?, ?, ?, ?, 0, 'Taslak')", (f_unv, donem, f"{kaydedilecek_tur_adi.upper()} (PRO)", w_dosya, datetime.now().strftime("%d.%m.%Y %H:%M"))); conn.commit(); conn.close()
        return send_file(w_dosya, as_attachment=True)
    finally:
        try: shutil.rmtree(kullanici_upload_klasoru)
        except: pass

@app.route("/teklif-olustur", methods=["POST"])
def teklif_olustur():
    if "role" not in session: return "Yetkisiz erişim", 401
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT ymm_adi, ymm_oda, ymm_sicil, ymm_muhur, ymm_adres, ymm_tel, api_key FROM ayarlar WHERE id=1")
    ayarlar = c.fetchone(); conn.close()
    w_dosya = teklif_sozlesme_hazirla(request.form.get("teklif_firma"), request.form.get("teklif_ciro"), request.form.get("teklif_aktif"), request.form.get("teklif_isci"), ayarlar[0:6], ayarlar[6] if ayarlar else "")
    if w_dosya.startswith("Hata"): return w_dosya, 400
    return send_file(w_dosya, as_attachment=True)

@app.route("/belgeye-sor", methods=["POST"])
def belgeye_sor_web():
    if "role" not in session: return "Yetkisiz erişim", 401
    soru = request.form.get("soru"); dosyalar = request.files.getlist("dosyalar")
    if not soru or not dosyalar or not dosyalar[0].filename: return "Eksik parametre.", 400
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT api_key FROM ayarlar WHERE id=1"); k = c.fetchone(); conn.close()
    islem_id = str(uuid.uuid4()); kullanici_upload_klasoru = os.path.join(UPLOAD_BASE_FOLDER, islem_id)
    os.makedirs(kullanici_upload_klasoru, exist_ok=True)
    try:
        for f in dosyalar:
            if f.filename: f.save(os.path.join(kullanici_upload_klasoru, secure_filename(f.filename)))
        return belge_sorgula(soru, kullanici_upload_klasoru, k[0] if k else "")
    finally:
        try: shutil.rmtree(kullanici_upload_klasoru)
        except: pass

@app.route("/mevzuat-danismani")
def mevzuat_danismani():
    if "role" not in session: return redirect(url_for("login"))
    return render_template("mevzuat_danismani.html", role=session["role"])

@app.route("/api/mevzuat-sor", methods=["POST"])
def api_mevzuat_sor():
    if "role" not in session: return "Yetkisiz erişim", 401
    soru = request.form.get("soru")
    if not soru: return "Soru boş olamaz.", 400
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT api_key FROM ayarlar WHERE id=1"); k = c.fetchone(); conn.close()
    return genel_mevzuat_sor(soru, api_key=k[0] if k else "")

@app.route("/gecmis")
def gecmis_raporlar():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT id, firma, donem, rapor_turu, tarih, yildizli FROM raporlar WHERE yildizli = 1 ORDER BY id DESC"); yildizli = c.fetchall()
    c.execute("SELECT id, firma, donem, rapor_turu, tarih, yildizli FROM raporlar WHERE yildizli = 0 ORDER BY id DESC"); diger = c.fetchall()
    conn.close()
    return render_template("gecmis.html", yildizli_raporlar=yildizli, diger_raporlar=diger)

@app.route("/indir/<int:id>")
def indir(id):
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT dosya_yolu FROM raporlar WHERE id=?", (id,)); kayit = c.fetchone(); conn.close()
    if kayit and os.path.exists(kayit[0]): return send_file(kayit[0], as_attachment=True)
    return "Bulunamadı.", 404

@app.route("/takvim")
def takvim_sayfasi():
    if "role" not in session: return redirect(url_for("login"))
    if guest_mi():
        mail_ayarlari = ("", "", "")
        yaklasanlar = []
        gecmisler = []
    else:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("SELECT gonderici_mail, hedef_mail FROM mail_ayarlari WHERE id=1")
        mail_satiri = c.fetchone() or ("", "")
        # App password HTML'e geri gönderilmez; boş alan mevcut şifreyi korur.
        mail_ayarlari = (mail_satiri[0], "", mail_satiri[1])
        simdi_str = datetime.now().strftime("%Y-%m-%dT%H:%M"); yedi_gun_once = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M")
        c.execute("DELETE FROM takvim WHERE tarih_saat < ?", (yedi_gun_once,)); conn.commit()
        c.execute("SELECT id, firma_adi, baslik, tarih_saat, aciklama FROM takvim WHERE tarih_saat >= ? ORDER BY tarih_saat ASC", (simdi_str,)); yaklasanlar = c.fetchall()
        c.execute("SELECT id, firma_adi, baslik, tarih_saat, aciklama FROM takvim WHERE tarih_saat < ? ORDER BY tarih_saat DESC", (simdi_str,)); gecmisler = c.fetchall()
        conn.close()
    return render_template("takvim.html", role=session["role"], mail_ayarlari=mail_ayarlari, etkinlikler=yaklasanlar, gecmis_etkinlikler=gecmisler)

@app.route("/takvim-ekle", methods=["POST"])
def takvim_ekle():
    if "role" not in session: return redirect(url_for("login"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("INSERT INTO takvim (firma_adi, baslik, tarih_saat, aciklama) VALUES (?, ?, ?, ?)", (request.form.get("firma_adi"), request.form.get("baslik"), request.form.get("tarih_saat"), request.form.get("aciklama")))
    conn.commit(); conn.close()
    return redirect(url_for("takvim_sayfasi"))

@app.route("/takvim-sil/<int:id>", methods=["POST"])
def takvim_sil(id):
    if "role" not in session: return redirect(url_for("login"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("DELETE FROM takvim WHERE id=?", (id,))
    conn.commit(); conn.close()
    return redirect(url_for("takvim_sayfasi"))

@app.route("/takvim-ayarlar-kaydet", methods=["POST"])
def takvim_ayarlar_kaydet():
    if session.get("role") != "admin": return redirect(url_for("ana_sayfa"))
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT gonderici_sifre FROM mail_ayarlari WHERE id=1")
    mevcut = c.fetchone()
    mevcut_sifre = mevcut[0] if mevcut else ""
    yeni_sifre = request.form.get("gonderici_sifre") or ""
    kaydedilecek_sifre = yeni_sifre if yeni_sifre else mevcut_sifre
    c.execute(
        "UPDATE mail_ayarlari SET gonderici_mail=?, gonderici_sifre=?, hedef_mail=? WHERE id=1",
        (request.form.get("gonderici_mail"), kaydedilecek_sifre, request.form.get("hedef_mail"))
    )
    conn.commit(); conn.close()
    return redirect(url_for("takvim_sayfasi"))

if __name__ == "__main__":
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "5000"))
    debug = _env_bool("FLASK_DEBUG", False)
    app.run(debug=debug, host=host, port=port, use_reloader=False)
