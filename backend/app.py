import os
import urllib.request
import xml.etree.ElementTree as ET
import re
from datetime import datetime
import traceback

import pandas as pd
import pymupdf as fitz
from google import genai
from google.genai import types
from docx import Document
from docx.shared import RGBColor, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

from dotenv import load_dotenv
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))

RAPOR_MODEL = "gemini-2.5-pro"
SORU_MODEL = "gemini-2.5-flash"

OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
SAMPLE_REPORTS_DIR = os.path.join(BASE_DIR, "sample_reports")


def api_key_al(api_key=""):
    if api_key and api_key.strip():
        return api_key.strip()

    env_key = os.getenv("GEMINI_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()

    return ""


def temiz_dosya_adi(metin):
    metin = str(metin).strip()
    temiz = "".join([c if c.isalnum() else "_" for c in metin])
    return temiz or "rapor"


def tcmb_kurlari_cek():
    try:
        response = urllib.request.urlopen(
            "https://www.tcmb.gov.tr/kurlar/today.xml",
            timeout=5
        )
        root = ET.parse(response).getroot()

        usd_node = root.find(".//Currency[@CurrencyCode='USD']/BanknoteSelling")
        eur_node = root.find(".//Currency[@CurrencyCode='EUR']/BanknoteSelling")

        usd = usd_node.text if usd_node is not None else "Erişilemedi"
        eur = eur_node.text if eur_node is not None else "Erişilemedi"

        return {
            "USD": usd,
            "EUR": eur
        }

    except Exception:
        return {
            "USD": "Erişilemedi",
            "EUR": "Erişilemedi"
        }


def gemini_cevap_uret(prompt, api_key="", model=RAPOR_MODEL, google_search=False):
    key = api_key_al(api_key)

    if not key:
        print("\n❌ HATA: Gemini API anahtarı bulunamadı!\n")
        return "Hata: Gemini API anahtarı bulunamadı. Ayarlardan API key girin veya .env dosyasına GEMINI_API_KEY ekleyin.", "ERROR"

    client = genai.Client(api_key=key)

    def istek_at(kullanilacak_model):
        if google_search:
            try:
                resp = client.models.generate_content(
                    model=kullanilacak_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        tools=[{"google_search": {}}],
                        temperature=0.2
                    )
                )
                return resp.text
            except Exception:
                pass
        
        resp = client.models.generate_content(
            model=kullanilacak_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2
            )
        )
        return resp.text

    try:
        return istek_at(model), "PRO"
        
    except Exception as hata:
        hata_mesaji = str(hata)
        print(f"\n⚠️ İlk model ({model}) ile bağlantı başarısız oldu: {hata_mesaji}")
        
        if model == RAPOR_MODEL:
            print(f"\n🔄 GOOGLE SUNUCULARI YOĞUN! Otomatik olarak daha hızlı olan 'Flash' modeline geçilip rapor yazılıyor...\n")
            try:
                return istek_at(SORU_MODEL), "FLASH"
            except Exception as hata2:
                print(f"\n❌ YEDEK FLASH MODELİ DE ÇÖKTÜ:\n")
                traceback.print_exc()
                return f"Hata: Her iki yapay zeka modeli de yanıt vermedi - {hata2}", "ERROR"
        else:
            print(f"\n❌ YAPAY ZEKA BAĞLANTI HATASI:\n")
            traceback.print_exc()
            return f"Hata: Gemini API - {hata}", "ERROR"


def yuklenen_dosyalari_oku(uploads_dir):
    excel_metin = ""
    pdf_metin = ""
    word_metin = ""

    if not os.path.exists(uploads_dir):
        return "", "", f"Hata: {uploads_dir} klasörü bulunamadı."

    for dosya in os.listdir(uploads_dir):
        dosya_yolu = os.path.join(uploads_dir, dosya)
        dosya_lower = dosya.lower()

        if dosya_lower.endswith((".xlsx", ".xls")):
            try:
                excel_sayfalari = pd.read_excel(
                    dosya_yolu,
                    sheet_name=None
                )
                for sayfa_adi, tablo in excel_sayfalari.items():
                    excel_metin += f"\n\n--- {dosya} / {sayfa_adi} ---\n"
                    excel_metin += tablo.to_string(index=False)
            except Exception as hata:
                excel_metin += f"\nExcel okunamadı ({dosya}): {hata}"

        elif dosya_lower.endswith(".pdf"):
            try:
                with fitz.open(dosya_yolu) as pdf:
                    for sayfa_no, sayfa in enumerate(pdf, start=1):
                        pdf_metin += f"\n\n--- {dosya} / Sayfa {sayfa_no} ---\n"
                        pdf_metin += sayfa.get_text()
            except Exception as hata:
                pdf_metin += f"\nPDF okunamadı ({dosya}): {hata}"

        elif dosya_lower.endswith(".docx"):
            try:
                belge = Document(dosya_yolu)
                word_metin += f"\n\n--- {dosya} ---\n"
                for paragraf in belge.paragraphs:
                    if paragraf.text.strip():
                        word_metin += paragraf.text + "\n"
                for tablo in belge.tables:
                    for satir in tablo.rows:
                        hucreler = [
                            hucre.text.strip().replace("\n", " ")
                            for hucre in satir.cells
                        ]
                        word_metin += "| " + " | ".join(hucreler) + " |\n"
            except Exception as hata:
                word_metin += f"\nWord okunamadı ({dosya}): {hata}"

    return excel_metin, pdf_metin, word_metin


def ornek_kv_raporu_oku():
    ornek_rapor = ""
    ornek_yol = os.path.join(SAMPLE_REPORTS_DIR, "kv_indirim_istisna_ornek.docx")
    if not os.path.exists(ornek_yol):
        return ""
    try:
        belge = Document(ornek_yol)
        for paragraf in belge.paragraphs:
            if paragraf.text.strip():
                ornek_rapor += paragraf.text + "\n"
        for tablo in belge.tables:
            for satir in tablo.rows:
                hucreler = [hucre.text.strip().replace("\n", " ") for hucre in satir.cells]
                ornek_rapor += "| " + " | ".join(hucreler) + " |\n"
    except Exception as hata:
        ornek_rapor = f"Örnek rapor okunamadı: {hata}"
    return ornek_rapor


def ornek_tam_tasdik_raporu_oku():
    ornek_rapor = ""
    ornek_yol = os.path.join(SAMPLE_REPORTS_DIR, "tam_tasdik_ornek.docx")
    if not os.path.exists(ornek_yol):
        return ""
    try:
        belge = Document(ornek_yol)
        for paragraf in belge.paragraphs:
            if paragraf.text.strip():
                ornek_rapor += paragraf.text + "\n"
        for tablo in belge.tables:
            for satir in tablo.rows:
                hucreler = [hucre.text.strip().replace("\n", " ") for hucre in satir.cells]
                ornek_rapor += "| " + " | ".join(hucreler) + " |\n"
    except Exception as hata:
        ornek_rapor = f"Örnek rapor okunamadı: {hata}"
    return ornek_rapor


def xml_ile_hucre_boya(cell, hex_color):
    """Word hücre arka planını XML seviyesinde boyar."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)


def alt_bilgi_sayfa_numarasi_ekle(run):
    """Word alt bilgisine dinamik canlı sayfa numarası alanı ekler."""
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def word_raporu_yaz(rapor_metni, word_dosyasi, rapor_adi="", firma="", donem="", y_adi=""):
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    doc = Document()
    
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Arial'
    font.size = Pt(11)
    font.color.rgb = RGBColor(15, 23, 42)
    
    section = doc.sections[0]
    section.top_margin = Pt(72)
    section.bottom_margin = Pt(72)
    section.left_margin = Pt(72)
    section.right_margin = Pt(72)
    section.different_first_page_header_footer = True
    
    header = section.header
    header_p = header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    h_run = header_p.add_run("T.C. YEMİNLİ MALİ MÜŞAVİRLİK TASDİK RAPORU")
    h_run.font.name = 'Arial'
    h_run.font.size = Pt(8.5)
    h_run.font.color.rgb = RGBColor(148, 163, 184)
    
    footer = section.footer
    footer_p = footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f_run = footer_p.add_run("Sayfa ")
    f_run.font.name = 'Arial'
    f_run.font.size = Pt(9.5)
    f_run.font.color.rgb = RGBColor(100, 116, 139)
    alt_bilgi_sayfa_numarasi_ekle(f_run)

    for _ in range(5): doc.add_paragraph("")
    
    p_tc = doc.add_paragraph()
    p_tc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_tc = p_tc.add_run("T. C.\nYEMİNLİ MALİ MÜŞAVİRLİK\nTASDİK RAPORU")
    r_tc.font.name = 'Arial'
    r_tc.font.size = Pt(14)
    r_tc.font.bold = True
    r_tc.font.color.rgb = RGBColor(30, 41, 59)
    
    for _ in range(4): doc.add_paragraph("")
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run(rapor_adi.upper())
    r_title.font.name = 'Arial'
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(37, 99, 235)
    
    for _ in range(5): doc.add_paragraph("")
    
    p_detay = doc.add_paragraph()
    p_detay.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_detay.paragraph_format.line_spacing = 1.4
    
    r_detay = p_detay.add_run(f"MÜKELLEF UNVANI:\n{firma.upper()}\n\n")
    r_detay.font.bold = True
    r_detay.font.size = Pt(12)
    
    r_detay2 = p_detay.add_run(f"MALİ DÖNEM / YIL: {donem}\n\nYEMİNLİ MALİ MÜŞAVİR: {y_adi}\n")
    r_detay2.font.size = Pt(11)
    r_detay2.font.color.rgb = RGBColor(71, 85, 105)
    
    doc.add_page_break()

    table_data = []
    in_table = False

    for satir in rapor_metni.split("\n"):
        sat_s = satir.strip()
        if not sat_s:
            continue
        sat_s = sat_s.replace("**", "").replace("###", "").strip()

        # DİKKAT: EN ZIRHLI TABLO YAKALAYICI (Kırık Tabloları Bile Çözer)
        if "|" in sat_s:
            clean_s = sat_s.replace("|", "").replace("-", "").replace(":", "").replace(" ", "")
            if len(clean_s) == 0:
                continue

            hucreler = [h.strip() for h in sat_s.split("|")]
            
            if len(hucreler) > 0 and hucreler[0] == "": hucreler.pop(0)
            if len(hucreler) > 0 and hucreler[-1] == "": hucreler.pop()
            
            if hucreler:
                table_data.append(hucreler)
                in_table = True
            continue

        if in_table and table_data:
            max_cols = max(len(row) for row in table_data)
            tablo = doc.add_table(rows=len(table_data), cols=max_cols)
            tablo.style = "Table Grid"
            
            for r_idx, row in enumerate(table_data):
                for c_idx in range(max_cols):
                    deger = row[c_idx] if c_idx < len(row) else ""
                    cell = tablo.cell(r_idx, c_idx)
                    cell.text = deger
                    
                    cell_p = cell.paragraphs[0]
                    cell_p.paragraph_format.space_before = Pt(5)
                    cell_p.paragraph_format.space_after = Pt(5)
                    cell_run = cell_p.runs[0] if cell_p.runs else cell_p.add_run()
                    cell_run.font.name = 'Arial'
                    
                    if r_idx == 0:
                        xml_ile_hucre_boya(cell, "1E293B")
                        cell_run.font.bold = True
                        cell_run.font.size = Pt(10)
                        cell_run.font.color.rgb = RGBColor(255, 255, 255)
                        cell_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    else:
                        cell_run.font.size = Pt(9.5)
                        if r_idx % 2 == 0:
                            xml_ile_hucre_boya(cell, "F8FAFC")

            p_ara = doc.add_paragraph("")
            p_ara.paragraph_format.space_after = Pt(12)
            table_data = []
            in_table = False

        if sat_s != "---":
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.25
            
            is_heading = False
            parcalar = sat_s.split(" ")
            if parcalar[0].endswith(".") and (parcalar[0].replace(".", "").isdigit() or any(char in parcalar[0] for char in ["I","V","X"])):
                is_heading = True
            elif sat_s.isupper() and len(sat_s) < 60:
                is_heading = True
                
            if is_heading:
                p.paragraph_format.space_before = Pt(18)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.keep_with_next = True
                p_run = p.add_run(sat_s)
                p_run.font.name = 'Arial'
                p_run.font.size = Pt(13)
                p_run.font.bold = True
                p_run.font.color.rgb = RGBColor(30, 41, 59)
            else:
                p.paragraph_format.space_after = Pt(6)
                p_run = p.add_run(sat_s)
                p_run.font.name = 'Arial'
                p_run.font.size = Pt(11)

    if in_table and table_data:
        max_cols = max(len(row) for row in table_data)
        tablo = doc.add_table(rows=len(table_data), cols=max_cols)
        tablo.style = "Table Grid"
        for r_idx, row in enumerate(table_data):
            for c_idx in range(max_cols):
                deger = row[c_idx] if c_idx < len(row) else ""
                cell = tablo.cell(r_idx, c_idx)
                cell.text = deger
                if r_idx == 0:
                    xml_ile_hucre_boya(cell, "1E293B")
                    if cell.paragraphs[0].runs:
                        cell.paragraphs[0].runs[0].font.bold = True
                        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)

    doc.save(word_dosyasi)


def rapor_olustur(
    rapor_turu,
    firma,
    donem,
    ozel_bilgi,
    uploads_dir="uploads",
    vergi_dairesi="",
    vergi_no="",
    ymm_info=None,
    api_key=""
):
    try:
        rapor_adlari = {
            "1": "Nakdi Sermaye Artisi Indirimi Raporu",
            "2": "Gayrimenkul Satis Kazanci Istisnasi Raporu",
            "3": "Kurumlar Vergisi Indirim ve Istisna Tasdik Raporu",
            "4": "Tam Tasdik Raporu"
        }
        
        kisa_adlari = {
            "1": "NAKDI_SERMAYE",
            "2": "GAYRIMENKUL",
            "3": "KV_TASDIK",
            "4": "TAM_TASDIK"
        }
        kisa_ad = kisa_adlari.get(str(rapor_turu), "RAPOR")
        
        yil_match = re.search(r'\d{4}', str(donem))
        yil = yil_match.group(0) if yil_match else datetime.now().strftime("%Y")
        
        tarih_str = datetime.now().strftime("%d%m%Y")
        
        rapor_adi = rapor_adlari.get(str(rapor_turu), "Bilinmeyen Rapor")

        if ymm_info:
            y_list = list(ymm_info) + ["-"] * 6
            y_adi, y_oda, y_sicil, y_muhur, y_adres, y_tel = y_list[:6]
        else:
            y_adi = "SONER KARAGÖZ"
            y_oda = "İSTANBUL YMM ODASI"
            y_sicil = "-"
            y_muhur = "-"
            y_adres = "-"
            y_tel = "-"

        excel_metin, pdf_metin, word_metin = yuklenen_dosyalari_oku(uploads_dir)

        ornek_rapor = ""
        if str(rapor_turu) == "3":
            ornek_rapor = ornek_kv_raporu_oku()
        elif str(rapor_turu) == "4":
            ornek_rapor = ornek_tam_tasdik_raporu_oku()

        kurlar = tcmb_kurlari_cek()
        kur_metni = (
            f"1 USD = {kurlar['USD']} TL, "
            f"1 EUR = {kurlar['EUR']} TL"
        )

        prompt = f"""
Sen bir Yeminli Mali Müşavir rapor motorusun.
Sohbet etme, yorum yapma, açıklama yapma.
Sadece resmi rapor metnini yaz.

Rapor Türü: {rapor_adi}
Firma Ünvanı: {firma}
Vergi Dairesi: {vergi_dairesi}
Vergi No: {vergi_no}
Dönem: {donem}
Özel Bilgi: {ozel_bilgi}

YMM Bilgileri:
Adı Soyadı: {y_adi}
Oda: {y_oda}
Sicil No: {y_sicil}
Mühür No: {y_muhur}
Adres: {y_adres}
Telefon: {y_tel}

Güncel TCMB Kurları:
{kur_metni}

Kurallar:
1. Rapor doğrudan "T.C." başlığı ile başlasın.
2. Resmi YMM tasdik raporu dili kullan.
3. Firma, vergi dairesi, vergi no, dönem ve YMM bilgilerini kesinlikle yukarıda verdiğim gibi aynen kullan. ASLA BAŞKA BİR İSİM VEYA SAYI UYDURMA.
4. Bilgileri uydurma. Eksik bilgi varsa [KONTROL EDİLECEK] yaz.
5. Tablo formatı oluştururken başlık satırları dahil her satırın en başına ve en sonuna kesinlikle "|" işaretini koy. Tire (-) içeren ayrım satırlarını unutma.
6. Eğer bir şablon (Örnek Rapor) verildiyse MUTLAKA o şablonun başlıklarına, formatına ve diline GÖRE YAZ.

İmza bölümü şu formatta olsun:
MÜKELLEFİN YETKİLİ TEMSİLCİSİ / YEMİNLİ MALİ MÜŞAVİR

ÖRNEK ŞABLON (BUNA GÖRE YAZILACAK):
{ornek_rapor}

YÜKLENEN EVRAKLAR (BU BİLGİLERLE DOLDURULACAK):
EXCEL İÇERİĞİ:
{excel_metin}
PDF İÇERİĞİ:
{pdf_metin}
WORD İÇERİĞİ:
{word_metin}
"""

        rapor_metni, kullanilan_model = gemini_cevap_uret(
            prompt=prompt,
            api_key=api_key,
            model=RAPOR_MODEL,
            google_search=True
        )

        if rapor_metni.startswith("Hata:"):
            return rapor_metni

        os.makedirs(OUTPUTS_DIR, exist_ok=True)
        
        dosya_adi = f"{yil}_{kisa_ad}_{temiz_dosya_adi(firma)}_{tarih_str}_{kullanilan_model}.docx"
        word_dosyasi = os.path.join(OUTPUTS_DIR, dosya_adi)

        word_raporu_yaz(
            rapor_metni=rapor_metni,
            word_dosyasi=word_dosyasi,
            rapor_adi=rapor_adi,
            firma=firma,
            donem=donem,
            y_adi=y_adi
        )

        return word_dosyasi
    
    except Exception as e:
        print(f"\n❌ RAPOR MOTORU ÇÖKTÜ:\n")
        traceback.print_exc()
        return f"Hata: Beklenmeyen bir motor hatası oluştu - {str(e)}"


def belge_sorgula(soru, uploads_dir="uploads", api_key=""):
    try:
        excel_metin, pdf_metin, word_metin = yuklenen_dosyalari_oku(uploads_dir)
        kurlar = tcmb_kurlari_cek()

        prompt = f"""
Sen deneyimli bir YMM belge analiz asistanısın.

Soru:
{soru}

Güncel TCMB Kurları:
USD: {kurlar["USD"]}
EUR: {kurlar["EUR"]}

Yüklenen evrak içerikleri:
EXCEL:\n{excel_metin}\nPDF:\n{pdf_metin}\nWORD:\n{word_metin}

Kurallar:
1. Evraklara göre net cevap ver.
2. Bilgi yoksa uydurma.
3. Gerekirse mevzuat açısından riskleri belirt.
4. Resmi ama anlaşılır yaz.
"""
        cevap, _ = gemini_cevap_uret(prompt=prompt, api_key=api_key, model=SORU_MODEL, google_search=True)
        return cevap
    except Exception as e:
        print(f"\n❌ BELGE SORGULAMA ÇÖKTÜ:\n")
        traceback.print_exc()
        return f"Hata: Belge Sorgulama - {str(e)}"


def genel_mevzuat_sor(soru, api_key=""):
    try:
        prompt = f"""
Sen deneyimli bir YMM mevzuat danışmanısın.

Soru:
{soru}

Kurallar:
1. Güncel mevzuata göre yanıtla.
2. Tebliğ, kanun, madde ve tarih belirt.
3. Emin olmadığın yerde kesin konuşma.
4. Resmi ve profesyonel yaz.
5. Gerekiyorsa risk ve dikkat edilecek hususları ayrıca belirt.
"""
        cevap, _ = gemini_cevap_uret(prompt=prompt, api_key=api_key, model=SORU_MODEL, google_search=True)
        return cevap
    except Exception as e:
        print(f"\n❌ MEVZUAT DANIŞMANI ÇÖKTÜ:\n")
        traceback.print_exc()
        return f"Hata: Mevzuat Danışmanı - {str(e)}"


# --- FİKİR 2: YMM ASGARİ ÜCRET TEKLİF & SÖZLEŞME JENERATÖRÜ ---
def teklif_sozlesme_hazirla(firma_adi, ciro, aktif, isci, ymm_info=None, api_key=""):
    try:
        if ymm_info:
            y_list = list(ymm_info) + ["-"] * 6
            y_adi, y_oda, y_sicil, y_muhur, y_adres, y_tel = y_list[:6]
        else:
            y_adi, y_oda, y_sicil, y_muhur, y_adres, y_tel = "SONER KARAGÖZ", "İSTANBUL YMM ODASI", "-", "-", "-", "-"

        prompt = f"""
Sen bir Yeminli Mali Müşavirsin. Aşağıdaki bilgilere sahip bir firma için resmi, profesyonel ve ikna edici bir "Tam Tasdik Hizmet Teklifi ve Sözleşme Taslağı" hazırla.

Firma Bilgileri:
- Firma Ünvanı: {firma_adi}
- Yıllık Cirosu: {ciro}
- Aktif Büyüklüğü: {aktif}
- Çalışan Sayısı: {isci}

YMM Bilgileri:
- Adı Soyadı: {y_adi}
- Oda/Sicil: {y_oda} / {y_sicil}
- İletişim: {y_tel}

Kurallar:
1. Başlık: YEMİNLİ MALİ MÜŞAVİRLİK TAM TASDİK HİZMET TEKLİFİ
2. Firmanın büyüklüğüne (ciro ve aktif) atıfta bulunarak neden tam tasdik yaptırmalarının onlar için faydalı olacağını (vergi incelemesi riskini azaltma vb.) 1 paragrafta açıkla.
3. Maliye Bakanlığı YMM Asgari Ücret Tarifesine uygun, tahmini ve makul bir yıllık denetim ücreti (TL cinsinden) belirle ve "Ücretlendirme" başlığı altında sun.
4. Hizmetin kapsamını (KDV iadesi hariç, kurumlar vergisi beyannamesi tasdiki vb.) maddeler halinde yaz.
5. Sadece resmi metni üret, merhaba gibi sohbet sözcükleri kullanma.
6. Alt kısma imza alanı aç.
"""
        metin, model = gemini_cevap_uret(prompt=prompt, api_key=api_key, model=SORU_MODEL, google_search=False)
        
        if metin.startswith("Hata:"):
            return metin

        os.makedirs(OUTPUTS_DIR, exist_ok=True)
        tarih_str = datetime.now().strftime("%d%m%Y_%H%M")
        dosya_adi = f"TEKLIF_{temiz_dosya_adi(firma_adi)}_{tarih_str}.docx"
        word_dosyasi = os.path.join(OUTPUTS_DIR, dosya_adi)

        word_raporu_yaz(rapor_metni=metin, word_dosyasi=word_dosyasi, rapor_adi="HİZMET TEKLİFİ VE SÖZLEŞME TASLAĞI", firma=firma_adi, donem=str(datetime.now().year), y_adi=y_adi)
        return word_dosyasi
    except Exception as e:
        traceback.print_exc()
        return f"Hata: Teklif Jeneratörü çöktü - {str(e)}"