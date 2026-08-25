import getpass
import os
import sqlite3
import sys

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "ymm_veritabani.db")
load_dotenv(os.path.join(BASE_DIR, ".env"))


def main():
    if not os.path.exists(DB_PATH):
        print("Veritabanı bulunamadı:", DB_PATH)
        print("Önce uygulamayı bir kez çalıştırın veya .env ile ilk kurulumu tamamlayın.")
        return 1

    yeni_kullanici = input("Yeni admin kullanıcı adı: ").strip()
    if not yeni_kullanici:
        print("Kullanıcı adı boş olamaz.")
        return 1

    sifre1 = getpass.getpass("Yeni admin şifresi: ")
    sifre2 = getpass.getpass("Yeni admin şifresi (tekrar): ")

    if not sifre1:
        print("Şifre boş olamaz.")
        return 1
    if len(sifre1) < 8:
        print("Şifre en az 8 karakter olmalıdır.")
        return 1
    if sifre1 != sifre2:
        print("Şifreler eşleşmiyor.")
        return 1

    conn = sqlite3.connect(DB_PATH)
    try:
        c = conn.cursor()
        c.execute("SELECT id FROM ayarlar WHERE id=1")
        if not c.fetchone():
            print("ayarlar tablosunda id=1 kaydı bulunamadı.")
            return 1

        c.execute(
            "UPDATE ayarlar SET admin_user=?, admin_pass=? WHERE id=1",
            (yeni_kullanici, generate_password_hash(sifre1)),
        )
        conn.commit()
    finally:
        conn.close()

    print("Admin kullanıcı adı ve şifresi güvenli şekilde güncellendi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
