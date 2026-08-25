# 🏛️ YMM AI Intelligence Hub (Yeminli Mali Müşavir Yapay Zeka Denetim Portalı)

Bu proje; Yeminli Mali Müşavirler (YMM) ve denetim firmaları için geliştirilmiş, **Google Gemini Yapay Zeka (PRO & Flash)** altyapısıyla güçlendirilmiş tam kapsamlı bir akıllı denetim, raporlama ve büro otomasyon sistemidir. 

Sistem; yüklenen Excel mizanları, PDF beyannameleri ve Word evraklarını saniyeler içinde analiz ederek mevzuata tam uygun resmi **Word (.docx) Tasdik Raporları** üretir.

---

## 🚀 Öne Çıkan Özellikler

* **🤖 Yapay Zeka Destekli Rapor Motoru:** Mizan ve beyannameleri çapraz kontrolden geçirerek standartlara uygun resmi YMM raporları hazırlar.
* **📄 Dinamik Şablon Yönetimi:** İstediğiniz kadar özel Word şablonunu (`.docx`) sisteme yükleyebilir, yapay zekanın sizin formatınıza göre rapor yazmasını sağlayabilirsiniz.
* **🔍 Evrak İçi Arama Motoru:** Yüklediğiniz karmaşık mali tablolar veya PDF'ler hakkında sisteme anlık sorular sorabilir, detaylı yanıtlar alabilirsiniz.
* **💬 Yapay Zeka Mevzuat Asistanı:** Güncel vergi kanunları, tebliğler ve sirkülerler hakkında YZ destekli mevzuat danışmanlığı alabilirsiniz.
* **👥 Personel & Rol Yönetimi:** Ofisinizdeki diğer çalışanlar için ayrı hesaplar açabilir, onların yaptığı tüm işlemleri sistem loglarından takip edebilirsiniz.
* **📊 Anlık Mizan Analizi:** Yüklenen Excel mizanlarının borç/alacak dengesini anında kontrol eder ve faaliyet gideri dağılım grafiklerini sunar.
* **📈 İş Akışı Panosu (Kanban):** Raporlarınızı "Taslak", "Onay Bekliyor", "Vergi Dairesinde" ve "Tamamlandı" aşamalarında sürükle-bırak mantığıyla takip edin.
* **🗂️ Müşteri Portföyü (CRM):** Mükellef firmalarınızı havuzda toplayıp, rapor oluştururken hızlıca seçebilir, sözleşme durumlarını (anlaşmalı/anlaşılmayan) yönetebilirsiniz.
* **📅 Akıllı Ajanda ve Mail Hatırlatıcı:** Kritik vergi takvimi ve toplantılarınız için 24 saat kala otomatik mail hatırlatıcısı kurun.
* **📝 Otomatik Sözleşme Jeneratörü:** Firmaların ciro ve çalışan sayılarına göre resmi YMM Tam Tasdik Hizmet Teklifi ve Sözleşme taslakları oluşturun.
* **💾 Veritabanı Yedekleme:** Tek tıkla veritabanınızı yedekleyin, dilediğiniz zaman geçmiş yedeğe geri dönün.

---

## 🛠️ Kurulum Adımları / Installation Steps

### 🇹🇷 Türkçe Kurulum

**1. Gerekli Modüllerin Yüklenmesi (Backend & Frontend Bağımlılıkları):**
Terminalde projenin ana dizinindeyken sırasıyla şu komutları çalıştırarak tüm Python ve Node.js modüllerini kurun:

* **Python Kütüphaneleri:**
  ```bash
  pip install flask python-dotenv google-genai pandas pymupdf python-docx
  **_______________________________________________________________________________________________________________________
  🏛️ YMM AI Intelligence Hub (Certified Public Accountant AI Audit Portal)
This project is a comprehensive intelligent auditing, reporting, and office automation system developed for Certified Public Accountants (CPAs/YMMs) and audit firms, powered by the Google Gemini AI (PRO & Flash) infrastructure.

The system analyzes uploaded Excel trial balances (mizan), PDF tax returns, and Word documents within seconds to generate official Word (.docx) compliance reports that fully comply with legislation.

🚀 Key Features
🤖 AI-Powered Report Engine: Cross-checks trial balances and tax returns to prepare official CPA reports meeting industry standards.

📄 Dynamic Template Management: Upload as many custom Word templates (.docx) as you like and have the AI write reports matching your exact formatting.

🔍 Document Search Engine: Ask instant questions and get detailed answers regarding your uploaded complex financial tables or PDFs.

💬 AI Legislation Assistant: Get AI-powered legislation consultancy on current tax laws, communiqués, and circulations.

👥 Staff & Role Management: Create separate accounts for your office employees and track all their actions through system logs.

📊 Instant Trial Balance Analysis: Instantly checks the debit/credit balance of uploaded Excel trial balances and provides operating expense distribution charts.

📈 Workflow Board (Kanban): Track your reports through "Draft", "Pending Approval", "At Tax Office", and "Completed" stages.

🗂️ Customer Portfolio (CRM): Gather your taxpayer companies in a pool, easily select them during report generation, and manage contract statuses (agreed/disagreed).

📅 Smart Agenda & Email Reminder: Set up automatic email reminders 24 hours in advance for critical tax calendar events and meetings.

📝 Automated Contract Generator: Generate official CPA Full Compliance Service Proposals and Contract drafts based on companies' turnover and employee counts.

💾 Database Backup: Back up your database with a single click and restore it to a past backup whenever needed.

🛠️ Installation Steps
🇹🇷 Turkish Installation (Translated to English as requested)
1. Installing Required Modules (Backend & Frontend Dependencies):
While in the root directory of the project in your terminal, run the following commands sequentially to install all Python and Node.js modules:

Python Libraries:

Bash
pip install flask python-dotenv google-genai pandas pymupdf python-docx