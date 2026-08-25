# 🏛️ YMM AI Intelligence Hub

### Yeminli Mali Müşavir Yapay Zeka Destekli Denetim, Raporlama ve Büro Otomasyon Portalı

**Türkçe** | [English](#-english)

YMM AI Intelligence Hub; **Yeminli Mali Müşavirler (YMM), denetim ekipleri ve mali müşavirlik ofisleri** için geliştirilmiş, yapay zeka destekli bir **raporlama, evrak analizi ve büro otomasyon sistemi**dir.

Sistem; Excel mizanları, PDF beyannameleri, Word belgeleri, rapor süreçleri ve mükellef takibini tek panel altında toplamayı amaçlar.

Google Gemini API entegrasyonu sayesinde belge analizi, rapor taslağı oluşturma ve mevzuat odaklı yapay zeka desteği sunar.

> **Önemli:** Bu yazılım profesyonel karar verme süreçlerine yardımcı olmak amacıyla geliştirilmiştir. Yapay zeka tarafından üretilen tüm çıktılar kullanılmadan önce yetkili ve alanında uzman bir kişi tarafından kontrol edilmelidir.

---

## 🚀 Öne Çıkan Özellikler

### 🤖 Yapay Zeka Destekli Rapor Motoru

Mizan, beyanname ve destekleyici belgeleri analiz ederek Word (`.docx`) formatında YMM rapor taslakları oluşturur.

### 📄 Dinamik Word Şablon Yönetimi

Kullanıcıların kendi `.docx` şablonlarını sisteme eklemesine ve hazırlanan raporların ofis formatına uygun oluşturulmasına imkan verir.

### 🔍 Evrak İçi Arama

Yüklenen Excel, PDF ve Word belgeleri üzerinde doğal dil ile soru sorulabilir.

Sistem belge içeriğini analiz ederek ilgili veriler üzerinden yanıt üretir.

### 💬 Yapay Zeka Mevzuat Asistanı

Vergi mevzuatı, tebliğler, sirkülerler ve YMM uygulamaları hakkında yardımcı bir yapay zeka sohbet arayüzü sunar.

### 📊 Mizan Analizi

Excel mizanlarında:

- Borç / alacak dengesi
- Hesap dağılımları
- Finansal veriler
- Hesap hareketleri

analiz edilebilir.

### 👥 Personel ve Rol Yönetimi

Ofis çalışanları için ayrı kullanıcı hesapları oluşturulabilir.

Kullanıcılar farklı yetki seviyeleriyle sisteme erişebilir.

### 🛡️ Guest / Demo Rolü

`guest` rolü salt okunur şekilde sınırlandırılmıştır.

Guest kullanıcılar:

- gerçek mükellef verilerini değiştiremez,
- rapor oluşturamaz,
- dosya yükleyemez,
- AI işlemleri çalıştıramaz,
- hassas yönetim ekranlarına erişemez.

### 📈 İş Akışı Panosu

Kanban tabanlı iş akışı sistemi sayesinde rapor ve diğer çalışmalar farklı aşamalarda takip edilebilir.

Örnek:

```text
Taslak
↓
Onay Bekliyor
↓
Vergi Dairesinde
↓
Tamamlandı
```

### 🗂️ Mükellef Portföyü / CRM

Firma ve mükellef bilgileri merkezi bir panel üzerinden yönetilebilir.

### 📅 Ajanda ve Hatırlatıcı

Vergi tarihleri, toplantılar ve önemli işler için takvim kayıtları oluşturulabilir.

### 📝 Teklif / Sözleşme Oluşturma

Firma bilgileri kullanılarak hizmet teklifi ve sözleşme taslakları hazırlanabilir.

### 💾 Veritabanı Yedekleme

Uygulamanın SQLite veritabanı için yedek oluşturma ve geri yükleme desteği bulunur.

---

# 🧱 Kullanılan Teknolojiler

## Backend

- Python
- Flask
- SQLite
- Google Gemini API (`google-genai`)
- Pandas
- OpenPyXL
- xlrd
- PyMuPDF
- python-docx

## Frontend

- HTML
- CSS
- Tailwind CSS
- React
- TypeScript
- Vite
- Framer Motion
- Radix UI
- Lucide React

## Deployment

Uygulama lokal olarak kullanılabileceği gibi bir sunucu üzerinde de çalıştırılabilir.

Sunucu kurulumu için kullanılabilecek teknolojiler:

- Nginx
- PM2
- Let's Encrypt / Certbot
- Cloudflare

---

# 🔐 Güvenlik

Projede temel güvenlik önlemleri uygulanmıştır.

- Kaynak kod içerisinde sabit admin kullanıcı adı veya şifresi bulunmaz.
- İlk admin hesabı ortam değişkenleri üzerinden oluşturulur.
- Kullanıcı ve admin şifreleri veritabanında hashlenmiş olarak saklanır.
- Eski düz metin şifreler hash formatına dönüştürülebilir.
- `guest` rolü backend seviyesinde salt okunur olarak sınırlandırılır.
- Veri değiştiren isteklerde CSRF koruması uygulanır.
- Session cookie'leri `HttpOnly` ve `SameSite=Lax` özelliklerini kullanır.
- HTTPS ortamlarında Secure Cookie desteği bulunur.
- Yapay zeka sohbet çıktıları HTML'e eklenmeden önce güvenli şekilde işlenir.
- API anahtarları ve SMTP parolaları arayüz üzerinde tekrar görüntülenmez.
- Hassas çalışma dosyaları Git repository dışında tutulur.
- Güvenlik başlıkları kullanılır:
  - `Content-Security-Policy`
  - `X-Content-Type-Options`
  - `Referrer-Policy`
  - `Permissions-Policy`

> Hiçbir yazılım sistemi tamamen güvenli kabul edilmemelidir. Production ortamında uygulamanın güvenlik yapılandırmasının, kullanılan servislerin ve altyapının ayrıca değerlendirilmesi önerilir.

---

# 🛠️ Kurulum

## 1. Repository'yi klonlayın

```bash
git clone https://github.com/yigitkrgz/ymmassistantAI.git
cd ymmassistantAI
```

---

## 2. Python sanal ortamı oluşturun

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

# ⚙️ Ortam Değişkenleri

Gerçek `.env` dosyası repository içerisinde tutulmaz.

Öncelikle `.env.example` dosyasını kopyalayın.

### Windows

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

Temel yapı:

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
```

---

## 🔑 Flask Secret Key

`FLASK_SECRET_KEY`, Flask tarafından kullanıcı oturumlarını ve session verilerini güvenli şekilde imzalamak için kullanılır.

Bu değer:

- admin şifresi değildir,
- kullanıcı şifresi değildir,
- Gemini API anahtarı değildir.

Rastgele secret oluşturmak için:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Oluşturulan değer `.env` dosyasına eklenmelidir:

```env
FLASK_SECRET_KEY=URETILEN_DEGER
```

Gerçek `FLASK_SECRET_KEY` public repository içerisinde tutulmamalıdır.

---

# 👤 İlk Admin Hesabı

İlk çalıştırmadan önce `.env` içerisinde admin hesabı belirlenmelidir:

```env
INITIAL_ADMIN_USER=admin
INITIAL_ADMIN_PASSWORD=guclu_bir_sifre
```

Uygulama ilk kez başlatıldığında admin hesabı oluşturulur.

Şifre veritabanında düz metin olarak değil, **hashlenmiş** şekilde saklanır.

İlk admin oluşturulduktan sonra giriş bilgileri uygulama üzerinden yönetilebilir.

---

# ▶️ Uygulamayı Çalıştırma

```bash
python backend/web.py
```

Varsayılan adres:

```text
http://127.0.0.1:5000
```

Tarayıcı üzerinden bu adrese giderek uygulamaya erişebilirsiniz.

---

# 🎨 Frontend

Repository içerisinde hazır frontend bundle bulunmaktadır:

```text
static/js/ai-chat-bundle.js
```

React / TypeScript kodlarında değişiklik yapıldıysa frontend yeniden build edilebilir:

```bash
cd frontend
npm ci
npm run build
cd ..
```

---

# 🖥️ Sunucuda Çalıştırma

Uygulama varsayılan olarak:

```text
127.0.0.1:5000
```

üzerinde çalışacak şekilde yapılandırılmıştır.

Production ortamında Flask portunun doğrudan internete açılması yerine reverse proxy kullanılması önerilir.

Örnek mimari:

```text
Internet
   ↓
HTTPS
   ↓
Nginx
   ↓
Flask 127.0.0.1:5000
```

HTTPS kullanılan bir ortamda:

```env
COOKIE_SECURE=true
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
```

kullanılabilir.

Lokal ortamda:

```env
COOKIE_SECURE=false
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
```

kullanılabilir.

---

# 👤 Guest / Demo Kullanıcısı

Admin panelinden `guest` rolünde kullanıcı oluşturulabilir.

Guest kullanıcı sisteme giriş yapabilir ve arayüzü inceleyebilir ancak kritik işlemler backend tarafında engellenir.

Guest hesabı:

- veri ekleyemez,
- veri silemez,
- veri değiştiremez,
- rapor oluşturamaz,
- AI isteği gönderemez,
- dosya yükleyemez,
- yönetim ve hassas ofis ekranlarına erişemez.

---

# 🔑 Admin Şifresini Sıfırlama

Projede kaynak kod içerisine gömülmüş kalıcı bir master şifre bulunmaz.

Admin giriş bilgileri unutulursa:

```bash
python backend/reset_admin.py
```

komutu kullanılabilir.

Yeni şifre güvenli biçimde hashlenerek veritabanına kaydedilir.

---

# 🔒 Hassas ve Yerel Dosyalar

Aşağıdaki dosya ve klasörler çalışma ortamına özeldir ve repository içerisinde tutulmaz:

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

`.env.example` yalnızca örnek değişkenler ve placeholder değerler içerir.

Gerçek:

- API anahtarları,
- parolalar,
- secret keyler,
- kullanıcı verileri,
- mükellef dosyaları

repository içerisine eklenmemelidir.

---

# ⚠️ Uyarı, Garanti Reddi ve Sorumluluk Sınırı

Bu proje eğitim, yazılım geliştirme, iş akışı otomasyonu ve profesyonel destek amacıyla açık kaynak yazılım olarak sunulmaktadır.

Yazılım tarafından veya yapay zeka özellikleri aracılığıyla üretilen:

- YMM rapor taslakları,
- vergi ve mevzuat yorumları,
- finansal analizler,
- belge analizleri,
- hesaplamalar,
- öneriler,
- diğer tüm çıktılar

yalnızca **yardımcı niteliktedir**.

Bu çıktıların doğruluğu, güncelliği, eksiksizliği veya belirli bir kullanım amacı için uygunluğu garanti edilmez.

Herhangi bir çıktı profesyonel, mali, vergisel veya hukuki bir karar için kullanılmadan önce **yetkili ve alanında uzman bir kişi tarafından bağımsız olarak doğrulanmalıdır**.

Bu proje:

- hukuki danışmanlık,
- mali danışmanlık,
- vergi danışmanlığı,
- bağımsız denetim görüşü,
- resmi YMM görüşü

yerine geçmez.

Yazılım **"olduğu gibi" (AS IS)** ve herhangi bir açık veya zımni garanti olmaksızın sunulmaktadır.

Yazılımın kurulması, yapılandırılması, kullanılması ve ürettiği çıktıların değerlendirilmesi kullanıcının sorumluluğundadır.

Kullanıcılar; yazılımı kullanırken kendi ülkelerinde ve faaliyet alanlarında geçerli olan:

- mevzuata,
- mesleki standartlara,
- gizlilik yükümlülüklerine,
- veri koruma kurallarına,
- üçüncü taraf hizmet sağlayıcılarının kullanım şartlarına

uymaktan kendileri sorumludur.

Hassas, kişisel, mali veya mükelleflere ait verilerin üçüncü taraf yapay zeka servislerine gönderilmesinden önce ilgili hukuki ve mesleki gerekliliklerin değerlendirilmesi kullanıcının sorumluluğundadır.

**Uygulanabilir hukukun izin verdiği azami ölçüde**, proje geliştiricisi ve katkıda bulunanlar;

- veri kaybı,
- gelir veya kâr kaybı,
- finansal zarar,
- hatalı veya eksik raporlama,
- yanlış yapay zeka çıktıları,
- iş kesintisi,
- veri ihlali,
- üçüncü taraf servislerinden kaynaklanan sorunlar,
- doğrudan veya dolaylı zararlar

nedeniyle sorumluluk kabul etmez.

Bu bölüm MIT License kapsamında yer alan garanti ve sorumluluk sınırlamalarını tamamlayıcı açıklama niteliğindedir.

---

# 📜 Lisans

Bu proje **MIT License** kapsamında lisanslanmıştır.

MIT License; yazılımın kullanılmasına, değiştirilmesine, dağıtılmasına ve türev çalışmalar oluşturulmasına geniş ölçüde izin veren açık kaynak bir lisanstır.

Yazılım herhangi bir garanti verilmeden sunulur.

Lisansın tam metni için:

[LICENSE](LICENSE)

dosyasına bakınız.

---

# 🇬🇧 English

## YMM AI Intelligence Hub

### AI-Assisted Audit, Reporting and Office Automation Platform for YMM Professionals

YMM AI Intelligence Hub is an **AI-assisted reporting, document analysis and office automation platform** designed for Turkish Sworn-in Certified Public Accountants (YMM), audit teams and accounting offices.

The application brings document processing, trial balance analysis, AI-assisted reporting, client management and workflow tracking into a single interface.

Google Gemini integration provides AI-assisted document analysis, report drafting and legislation-related assistance.

> **Important:** The software is intended to assist professional workflows. All AI-generated outputs should be independently reviewed by a qualified professional before being relied upon.

---

# 🚀 Key Features

### 🤖 AI-Assisted Report Engine

Analyzes trial balances, declarations and supporting documents to create Word (`.docx`) report drafts.

### 📄 Dynamic Word Template Management

Users can provide custom `.docx` templates and generate reports according to their preferred office format.

### 🔍 Document Search

Natural-language questions can be asked about uploaded Excel, PDF and Word documents.

### 💬 AI Legislation Assistant

Provides an AI-powered conversational interface for tax legislation, communiqués, circulars and YMM-related workflows.

### 📊 Trial Balance Analysis

Analyzes:

- debit / credit balance,
- account distributions,
- financial data,
- account movements.

### 👥 Staff and Role Management

Separate accounts and permission levels can be created for office employees.

### 🛡️ Guest / Demo Role

The `guest` role is enforced as read-only.

Guest users cannot:

- modify real client data,
- generate reports,
- upload files,
- execute AI operations,
- access sensitive management screens.

### 📈 Workflow Board

A Kanban-based workflow system can be used to track reports and tasks.

### 🗂️ Client Portfolio / CRM

Client and company information can be managed from a centralized interface.

### 📅 Calendar and Reminders

Important tax dates, meetings and tasks can be tracked.

### 📝 Proposal / Contract Generation

Service proposals and contract drafts can be created using client information.

### 💾 Database Backup

SQLite database backups can be created and restored when necessary.

---

# 🧱 Tech Stack

## Backend

- Python
- Flask
- SQLite
- Google Gemini API (`google-genai`)
- Pandas
- OpenPyXL
- xlrd
- PyMuPDF
- python-docx

## Frontend

- HTML
- CSS
- Tailwind CSS
- React
- TypeScript
- Vite
- Framer Motion
- Radix UI
- Lucide React

## Deployment

The application can run locally or on a server.

Common deployment tools include:

- Nginx
- PM2
- Let's Encrypt / Certbot
- Cloudflare

---

# 🔐 Security

The project includes several baseline security controls:

- No hard-coded administrator username or password.
- Initial administrator credentials are configured using environment variables.
- User and administrator passwords are stored as hashes.
- Legacy plaintext passwords can be migrated to hashed values.
- The `guest` role is enforced as read-only by the backend.
- CSRF protection is applied to state-changing requests.
- Session cookies use `HttpOnly` and `SameSite=Lax`.
- Secure cookies can be enabled for HTTPS environments.
- AI-generated text is safely handled before being inserted into HTML.
- API keys and SMTP passwords are not rendered back into forms.
- Sensitive runtime files are excluded from Git.
- Security headers are applied.

> No software system should be considered completely secure. Production deployments should be independently reviewed and properly configured for their environment.

---

# 🛠️ Installation

## 1. Clone the repository

```bash
git clone https://github.com/yigitkrgz/ymmassistantAI.git
cd ymmassistantAI
```

## 2. Create a virtual environment

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

# ⚙️ Environment Variables

The real `.env` file is not included in the repository.

Create it from `.env.example`.

### Windows

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

Example:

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
```

---

## 🔑 Flask Secret Key

`FLASK_SECRET_KEY` is used by Flask to cryptographically sign session data.

Generate one with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Store the generated value only in the local `.env` file.

---

# 👤 Initial Administrator Account

Before first startup:

```env
INITIAL_ADMIN_USER=admin
INITIAL_ADMIN_PASSWORD=a_strong_password
```

The administrator password is stored as a secure hash.

---

# ▶️ Running the Application

```bash
python backend/web.py
```

Default address:

```text
http://127.0.0.1:5000
```

---

# 🖥️ Server Deployment

For production use, running Flask behind a reverse proxy is recommended.

```text
Internet
   ↓
HTTPS
   ↓
Nginx
   ↓
Flask 127.0.0.1:5000
```

For HTTPS environments:

```env
COOKIE_SECURE=true
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
```

---

# 👤 Guest / Demo User

Guest users may access the interface but backend restrictions prevent sensitive actions.

Guest users cannot:

- modify data,
- generate reports,
- execute AI requests,
- upload files,
- access sensitive administration screens.

---

# 🔑 Resetting the Administrator Password

There is no permanent hard-coded master password.

If administrator credentials are lost:

```bash
python backend/reset_admin.py
```

The new password is stored as a secure hash.

---

# 🔒 Local and Sensitive Files

The following runtime files are excluded from the repository:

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

Real API keys, passwords, secrets, user data and client documents should never be committed to the repository.

---

# ⚠️ Disclaimer, No Warranty and Limitation of Liability

This project is provided as open-source software for educational, software-development, workflow-automation and professional-assistance purposes.

Reports, tax interpretations, legislation explanations, financial analyses, document analyses, calculations, recommendations and any other outputs generated by the software or its AI features are provided **for assistance only**.

No representation or warranty is made regarding the accuracy, completeness, timeliness or fitness of any output for a particular purpose.

All outputs must be independently reviewed by a qualified professional before being relied upon for legal, financial, tax, audit or other professional decisions.

This project does not constitute:

- legal advice,
- financial advice,
- tax advice,
- an independent audit opinion,
- an official professional YMM opinion.

The software is provided **"AS IS"**, without warranties of any kind, express or implied.

Users are responsible for the installation, configuration and use of the software and for evaluating all generated outputs.

Users are also responsible for compliance with all applicable:

- laws and regulations,
- professional obligations,
- privacy requirements,
- data-protection requirements,
- third-party service terms.

Before sending confidential, financial, personal or client information to third-party AI services, users are responsible for determining whether such processing is permitted under applicable legal and professional requirements.

**To the maximum extent permitted by applicable law**, the developer and contributors shall not be liable for:

- loss of data,
- loss of profits or revenue,
- financial losses,
- inaccurate or incomplete reporting,
- incorrect AI-generated outputs,
- business interruption,
- data breaches,
- failures of third-party services,
- direct or indirect damages

arising from or related to the use of the software.

This disclaimer supplements the warranty and liability limitations contained in the MIT License.

---

# 📜 License

This project is licensed under the **MIT License**.

The MIT License permits broad use, modification and distribution of the software subject to its license terms.

The software is provided without warranty.

See the full license text in:

[LICENSE](LICENSE)
