# 🏛️ YMM AI Intelligence Hub
### Yeminli Mali Müşavir Yapay Zeka Denetim ve Büro Otomasyon Portalı

**Türkçe** | [English](#-english)

YMM AI Intelligence Hub; **Yeminli Mali Müşavirler (YMM), denetim ekipleri ve mali müşavirlik ofisleri** için geliştirilmiş, Google Gemini altyapısıyla desteklenen bir **raporlama, evrak analizi ve büro otomasyon sistemi**dir.

Sistem; Excel mizanları, PDF beyannameleri ve Word belgelerini işleyerek çalışma süreçlerini tek panel altında toplamayı, tekrar eden işleri azaltmayı ve rapor hazırlama sürecini hızlandırmayı amaçlar.

> **Not:** Yapay zeka tarafından üretilen rapor, mevzuat yorumu ve belge çıktıları profesyonel kullanıcı kontrolünden geçirilmelidir. Uygulama hukuki, mali veya vergisel danışmanlığın yerine geçmez.

---

## 🚀 Öne Çıkan Özellikler

- **🤖 Yapay Zeka Destekli Rapor Motoru**  
  Mizan, beyanname ve ek belgeleri analiz ederek Word (`.docx`) formatında YMM rapor taslakları oluşturur.

- **📄 Dinamik Word Şablon Yönetimi**  
  Kullanıcıların kendi `.docx` şablonlarını sisteme ekleyerek rapor çıktılarının ofis formatına göre hazırlanmasına imkan verir.

- **🔍 Evrak İçi Arama Motoru**  
  Yüklenen Excel, PDF ve Word belgeleri hakkında doğal dilde soru sorulabilir ve doküman içeriği üzerinden yanıt alınabilir.

- **💬 Yapay Zeka Mevzuat Asistanı**  
  Vergi mevzuatı, tebliğler, sirkülerler ve YMM uygulamaları hakkında yardımcı bir AI sohbet arayüzü sunar.

- **📊 Anlık Mizan Analizi**  
  Excel mizanlarının borç/alacak dengesini kontrol eder ve hesap dağılımlarını analiz eder.

- **👥 Personel ve Rol Yönetimi**  
  Ofis çalışanları için ayrı kullanıcı hesapları ve yetki seviyeleri tanımlanabilir.

- **🛡️ Salt Okunur Guest / Demo Rolü**  
  Demo kullanıcısı gerçek ofis verilerini değiştiremez, hassas ekranlara erişemez ve veri oluşturan işlemleri çalıştıramaz.

- **📈 İş Akışı Panosu (Kanban)**  
  Rapor ve iş süreçleri `Taslak`, `Onay Bekliyor`, `Vergi Dairesinde` ve `Tamamlandı` gibi aşamalarda takip edilebilir.

- **🗂️ Mükellef Portföyü (CRM)**  
  Firma bilgileri, sözleşme durumları ve ilgili çalışma kayıtları tek havuzda yönetilebilir.

- **📅 Akıllı Ajanda ve E-posta Hatırlatıcı**  
  Vergi takvimi, toplantılar ve kritik tarihler için hatırlatma kayıtları oluşturulabilir.

- **📝 Teklif / Sözleşme Jeneratörü**  
  Firma bilgileri kullanılarak hizmet teklifi ve sözleşme taslakları hazırlanabilir.

- **💾 Veritabanı Yedekleme**  
  Uygulama içinden veritabanı yedeği oluşturulabilir ve gerektiğinde önceki yedeklere dönülebilir.

---

## 🧱 Kullanılan Teknolojiler

### Backend

- Python
- Flask
- SQLite
- Google Gemini API (`google-genai`)
- Pandas
- OpenPyXL / xlrd
- PyMuPDF
- python-docx

### Frontend

- HTML / CSS
- Tailwind CSS
- React
- TypeScript
- Vite
- Framer Motion
- Radix UI
- Lucide React

### Deployment

- Nginx Reverse Proxy
- PM2
- Let's Encrypt / Certbot
- Cloudflare

---

## 🔐 Güvenlik

Uygulamada aşağıdaki temel güvenlik önlemleri bulunur:

- Kaynak kod içinde sabit admin kullanıcı adı veya admin şifresi tutulmaz.
- İlk admin hesabı ortam değişkenleriyle oluşturulur.
- Admin ve personel şifreleri veritabanında **hashlenmiş** olarak saklanır.
- Eski düz metin şifreler uygulama başlatıldığında hash formatına taşınabilir.
- `guest` rolü backend tarafında salt okunur olarak sınırlandırılır.
- Veri değiştiren isteklerde CSRF kontrolü uygulanır.
- Oturum cookie'leri `HttpOnly` ve `SameSite=Lax` olarak ayarlanır.
- HTTPS dağıtımlarında `COOKIE_SECURE=true` kullanılabilir.
- Flask varsayılan olarak `127.0.0.1` üzerinde çalışır ve reverse proxy arkasında kullanılabilir.
- `.env`, SQLite veritabanları, yüklenen dosyalar, çıktılar ve yedekler Git dışında tutulur.
- AI sohbetindeki metinler HTML'e eklenmeden önce güvenli biçimde işlenir.
- SMTP parola alanı ve API anahtarı gibi hassas değerler tekrar HTML'e basılmaz.
- `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy` ve `Permissions-Policy` başlıkları kullanılır.

### `FRAME_ANCESTORS`

`FRAME_ANCESTORS`, uygulamanın hangi origin'ler tarafından `iframe` içinde açılabileceğini belirleyen CSP ayarıdır. Bir şifre, token veya API anahtarı değildir.

Güvenli varsayılan:

```env
FRAME_ANCESTORS='self'
```

Uygulama başka bir siteye iframe olarak gömülecekse izin verilen origin açıkça eklenebilir:

```env
FRAME_ANCESTORS='self' https://portfolio.example.com
```

---

## 🛠️ Kurulum

### 1. Repository'yi klonlayın

```bash
git clone <repository-url>
cd gitymm
```

### 2. Python sanal ortamını oluşturun

#### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

#### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## ⚙️ Ortam Değişkenleri (`.env`)

Gerçek `.env` dosyası repository'de tutulmaz. Başlangıç için `.env.example` dosyasını kopyalayın.

### Windows

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

Örnek yapı:

```env
FLASK_SECRET_KEY=CHANGE_ME_WITH_A_RANDOM_64_CHAR_HEX

INITIAL_ADMIN_USER=admin
INITIAL_ADMIN_PASSWORD=CHANGE_ME

GEMINI_API_KEY=

COOKIE_SECURE=false
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false

MAX_UPLOAD_MB=50
FRAME_ANCESTORS='self'
```

### Flask Secret Key oluşturma

`FLASK_SECRET_KEY`, Flask'ın kullanıcı oturumlarını ve güvenlik açısından önemli session verilerini imzalamak için kullandığı gizli anahtardır. Kullanıcı şifresi veya veritabanı parolası değildir.

Rastgele bir anahtar üretmek için:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Üretilen değer gerçek `.env` dosyasındaki `FLASK_SECRET_KEY` alanına yazılmalıdır.

### İlk admin hesabı

İlk kurulum sırasında:

```env
INITIAL_ADMIN_USER=admin
INITIAL_ADMIN_PASSWORD=guclu_bir_ilk_sifre
```

değerleri kullanılır. Admin kaydı oluşturulduktan sonra giriş bilgileri uygulama üzerinden yönetilebilir.

---

## ▶️ Uygulamayı Çalıştırma

```bash
python backend/web.py
```

Varsayılan adres:

```text
http://127.0.0.1:5000
```

---

## 🎨 Frontend Bundle

Repository hazır `static/js/ai-chat-bundle.js` dosyasını içerir.

React / TypeScript tarafında değişiklik yapıldığında bundle yeniden oluşturulabilir:

```bash
cd frontend
npm ci
npm run build
cd ..
```

---

## 🖥️ Lokal ve Sunucu Kullanımı

### Lokal geliştirme

```env
COOKIE_SECURE=false
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
```

### HTTPS + reverse proxy

```env
COOKIE_SECURE=true
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
```

Önerilen sunucu mimarisi:

```text
Internet
   ↓
HTTPS / CDN
   ↓
Nginx :443
   ↓
Flask 127.0.0.1:5000
```

Flask uygulamasının portunu doğrudan internete açmak yerine Nginx gibi bir reverse proxy arkasında çalıştırmak önerilir.

---

## 👤 Guest / Demo Rolü

Admin panelinden `guest` rolünde bir kullanıcı oluşturulabilir.

Guest kullanıcı:

- uygulama arayüzünü gezebilir,
- gerçek mükellef ve rapor verilerini göremez,
- veri ekleyemez, silemez veya değiştiremez,
- AI sorgusu çalıştıramaz,
- dosya yükleyemez,
- ayar, log, yedek ve hassas ofis ekranlarına erişemez.

Bu rol, uygulamanın kontrollü bir canlı demosunun sunulması için kullanılabilir.

---

## 🔑 Admin Şifresini Sıfırlama

Kaynak kodda kalıcı bir master şifre bulunmaz.

Admin giriş bilgileri unutulursa uygulamanın çalıştığı makinede:

```bash
python backend/reset_admin.py
```

komutu çalıştırılabilir. Yeni şifre hashlenerek veritabanına kaydedilir.

---

## 🌐 iframe Entegrasyonu

Uygulama HTTPS üzerinden başka bir web uygulamasına gömülebilir:

```html
<iframe src="https://app.example.com"></iframe>
```

Parent sitenin origin'i `.env` içindeki `FRAME_ANCESTORS` değerine eklenmelidir:

```env
FRAME_ANCESTORS='self' https://portfolio.example.com
```

---

## 🔒 Hassas ve Yerel Dosyalar

Aşağıdaki dosya ve klasörler çalışma ortamına özeldir ve `.gitignore` tarafından hariç tutulur:

```text
.env
*.db
*.sqlite
*.sqlite3
uploads/
outputs/
backups/
node_modules/
.venv/
__pycache__/
```

`.env.example` yalnızca örnek değişken adları ve placeholder değerler içerir; gerçek secret değerleri içermez.

---

# 🇬🇧 English

### AI-Assisted Audit, Reporting and Office Automation Portal for YMM Professionals

YMM AI Intelligence Hub is an **AI-assisted reporting, document analysis and office automation platform** designed for Certified Public Accountants (YMM), audit teams and accounting offices.

The application brings Excel trial balances, PDF declarations, Word documents, workflow tracking and AI-assisted reporting into a single interface. Its goal is to reduce repetitive work and speed up document-heavy professional workflows.

> **Disclaimer:** AI-generated reports, legislation interpretations and document outputs should be reviewed by a qualified professional. The application does not replace legal, financial or tax advice.

---

## 🚀 Key Features

- **🤖 AI-Assisted Report Engine**  
  Analyzes trial balances, declarations and supporting documents to generate Word (`.docx`) report drafts.

- **📄 Dynamic Word Template Management**  
  Custom `.docx` templates can be used to match an office's preferred report format.

- **🔍 Document Search**  
  Users can ask natural-language questions about uploaded Excel, PDF and Word files.

- **💬 AI Legislation Assistant**  
  Provides a conversational interface for tax regulations, communiqués, circulars and YMM-related workflows.

- **📊 Trial Balance Analysis**  
  Checks debit/credit balance and analyzes account distributions in Excel trial balances.

- **👥 Staff and Role Management**  
  Supports separate user accounts and role-based access for office staff.

- **🛡️ Read-Only Guest / Demo Role**  
  Guest users cannot modify production data, access sensitive office screens, upload files or run data-changing actions.

- **📈 Kanban Workflow Board**  
  Tracks reports and tasks across stages such as Draft, Pending Approval, Tax Office and Completed.

- **🗂️ Client Portfolio / CRM**  
  Manages company information, engagement status and related work records in one place.

- **📅 Calendar and E-mail Reminders**  
  Supports reminders for tax deadlines, meetings and critical dates.

- **📝 Proposal / Contract Generator**  
  Generates service proposal and contract drafts using client information.

- **💾 Database Backups**  
  Supports creating and restoring application database backups.

---

## 🧱 Tech Stack

### Backend

- Python
- Flask
- SQLite
- Google Gemini API (`google-genai`)
- Pandas
- OpenPyXL / xlrd
- PyMuPDF
- python-docx

### Frontend

- HTML / CSS
- Tailwind CSS
- React
- TypeScript
- Vite
- Framer Motion
- Radix UI
- Lucide React

### Deployment

- Nginx Reverse Proxy
- PM2
- Let's Encrypt / Certbot
- Cloudflare

---

## 🔐 Security

The application includes several baseline security controls:

- No hard-coded admin username or password in source code.
- Initial admin credentials are provided through environment variables.
- Admin and staff passwords are stored as password hashes.
- Legacy plaintext passwords can be migrated to hashed values during startup.
- The `guest` role is enforced as read-only on the backend.
- CSRF protection is applied to state-changing requests.
- Session cookies use `HttpOnly` and `SameSite=Lax`.
- `COOKIE_SECURE=true` can be enabled for HTTPS deployments.
- Flask binds to `127.0.0.1` by default and can run behind a reverse proxy.
- Environment files, databases, uploads, generated outputs and backups are excluded from Git.
- AI chat content is safely handled before being inserted into HTML.
- Sensitive values such as SMTP passwords and API keys are not rendered back into forms.
- Security headers include `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy` and `Permissions-Policy`.

### `FRAME_ANCESTORS`

`FRAME_ANCESTORS` controls which origins may embed the application inside an `iframe`. It is not a password, token or API key.

Secure default:

```env
FRAME_ANCESTORS='self'
```

To allow embedding from another website, add the parent origin explicitly:

```env
FRAME_ANCESTORS='self' https://portfolio.example.com
```

---

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd gitymm
```

### 2. Create a Python virtual environment

#### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

#### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## ⚙️ Environment Variables (`.env`)

The real `.env` file is not stored in the repository. Copy `.env.example` first.

### Windows

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

Example configuration:

```env
FLASK_SECRET_KEY=CHANGE_ME_WITH_A_RANDOM_64_CHAR_HEX

INITIAL_ADMIN_USER=admin
INITIAL_ADMIN_PASSWORD=CHANGE_ME

GEMINI_API_KEY=

COOKIE_SECURE=false
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false

MAX_UPLOAD_MB=50
FRAME_ANCESTORS='self'
```

### Generate a Flask Secret Key

`FLASK_SECRET_KEY` is used by Flask to cryptographically sign session data. It is not a user password or database password.

Generate a random key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Store the generated value only in the local/server `.env` file.

### Initial Admin Account

On first startup, the application uses:

```env
INITIAL_ADMIN_USER=admin
INITIAL_ADMIN_PASSWORD=a_strong_initial_password
```

After the admin record has been created, credentials can be managed from the application.

---

## ▶️ Running the Application

```bash
python backend/web.py
```

Default address:

```text
http://127.0.0.1:5000
```

---

## 🎨 Frontend Bundle

The repository includes a prebuilt `static/js/ai-chat-bundle.js` file.

After changing the React / TypeScript source:

```bash
cd frontend
npm ci
npm run build
cd ..
```

---

## 🖥️ Local and Server Configuration

### Local development

```env
COOKIE_SECURE=false
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
```

### HTTPS behind a reverse proxy

```env
COOKIE_SECURE=true
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
```

Recommended deployment layout:

```text
Internet
   ↓
HTTPS / CDN
   ↓
Nginx :443
   ↓
Flask 127.0.0.1:5000
```

Running Flask behind a reverse proxy is recommended instead of exposing its application port directly to the internet.

---

## 👤 Guest / Demo Role

A user with the `guest` role can be created from the admin panel.

Guest users can browse the demo interface but cannot:

- view real client/report data,
- create, delete or modify data,
- run AI requests,
- upload files,
- access settings, logs, backups or sensitive office screens.

This role can be used to provide a controlled live demonstration of the application.

---

## 🔑 Resetting the Admin Password

There is no permanent master password hard-coded in the project.

If the admin credentials are lost, run:

```bash
python backend/reset_admin.py
```

The new password is stored as a hash in the database.

---

## 🌐 iframe Integration

The application can be embedded in another HTTPS website:

```html
<iframe src="https://app.example.com"></iframe>
```

Add the parent site's origin to `FRAME_ANCESTORS`:

```env
FRAME_ANCESTORS='self' https://portfolio.example.com
```

---

## 🔒 Local and Sensitive Files

The following files and directories are environment-specific and are excluded through `.gitignore`:

```text
.env
*.db
*.sqlite
*.sqlite3
uploads/
outputs/
backups/
node_modules/
.venv/
__pycache__/
```

`.env.example` contains only example variable names and placeholder values. Real secrets belong in the local/server `.env` file.

---

## ⚠️ Disclaimer

This project is intended for software development, workflow automation and professional-assistance use. AI-generated financial, tax or legal content should not be treated as a final professional opinion without qualified human review.
