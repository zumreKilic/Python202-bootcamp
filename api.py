import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import json

# --- Book Sınıfı (JSON'dan dict'e çevirme metodu eklendi) ---
class Book:
    def __init__(self, title, author, isbn):
        self.title = title
        self.author = author
        self.isbn = isbn

    def __str__(self):
        return f'"{self.title}" by {self.author} (ISBN: {self.isbn})'

    def to_dict(self):
        return {"title": self.title, "author": self.author, "isbn": self.isbn}

# --- Database Sınıfı (SQLite İşlemleri) ---
class Database:
    def __init__(self, db_name="library.db"):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_table()

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
            self.cursor = self.conn.cursor()
        except sqlite3.Error as e:
            print(f"Veritabanı bağlantı hatası: {e}")

    def create_table(self):
        if self.conn:
            try:
                self.cursor.execute("""
                    CREATE TABLE IF NOT EXISTS books (
                        isbn TEXT PRIMARY KEY,
                        title TEXT NOT NULL,
                        author TEXT NOT NULL
                    )
                """)
                self.conn.commit()
            except sqlite3.Error as e:
                print(f"Tablo oluşturma hatası: {e}")

    def close(self):
        if self.conn:
            self.conn.close()

    def execute_query(self, query, params=()):
        if self.conn:
            try:
                self.cursor.execute(query, params)
                self.conn.commit()
                return True
            except sqlite3.Error as e:
                print(f"Sorgu çalıştırma hatası: {e}")
                raise e # Hatanın tekrar fırlatılmasını sağla
        return False

    def fetch_all(self, query, params=()):
        if self.conn:
            try:
                self.cursor.execute(query, params)
                return self.cursor.fetchall()
            except sqlite3.Error as e:
                print(f"Veri çekme hatası: {e}")
                return []
        return []

    def fetch_one(self, query, params=()):
        if self.conn:
            try:
                self.cursor.execute(query, params)
                return self.cursor.fetchone()
            except sqlite3.Error as e:
                print(f"Veri çekme hatası: {e}")
                return None
        return None

# --- Library Sınıfı (SQLite ile entegre) ---
class Library:
    def __init__(self, db_name="library.db"):
        self.db = Database(db_name)

    def add_book(self, isbn: str):
        try:
            # Open Library API'den kitap bilgilerini çek
            open_library_url = f"https://openlibrary.org/isbn/{isbn}.json"
            response = httpx.get(open_library_url, follow_redirects=True)
            response.raise_for_status()  # HTTP hatalarını yakala (4xx veya 5xx)
            book_data = response.json()

            title = book_data.get("title", "Bilinmeyen Başlık")
            authors = book_data.get("authors", [])
            author_names = ", ".join([author.get("name", "Bilinmeyen Yazar") for author in authors])

            if not author_names:
                author_names = "Bilinmeyen Yazar"

            # Kitabı veritabanına ekle
            query = "INSERT INTO books (isbn, title, author) VALUES (?, ?, ?)"
            try:
                if self.db.execute_query(query, (isbn, title, author_names)):
                    return Book(title, author_names, isbn)
                else:
                    raise Exception("Kitap veritabanına eklenemedi.")
            except sqlite3.IntegrityError as e:
                if "UNIQUE constraint failed" in str(e):
                    raise HTTPException(status_code=400, detail=f"ISBN {isbn} numaralı kitap zaten kütüphanede mevcut.")
                else:
                    raise HTTPException(status_code=500, detail=f"Veritabanı kısıtlama hatası: {e}")
            except sqlite3.Error as e:
                raise HTTPException(status_code=500, detail=f"Veritabanı hatası: {e}")

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                raise HTTPException(status_code=404, detail=f"ISBN {isbn} ile kitap bulunamadı.")
            else:
                raise HTTPException(status_code=e.response.status_code, detail=f"Open Library API hatası: {e}")
        except httpx.RequestError as e:
            raise HTTPException(status_code=500, detail=f"Ağ hatası: Open Library API'ye bağlanılamadı. {e}")
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="Open Library API'den geçersiz yanıt alındı.")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Beklenmeyen bir hata oluştu: {e}")

    def remove_book(self, isbn: str):
        query = "DELETE FROM books WHERE isbn = ?"
        if self.db.execute_query(query, (isbn,)): # Tek elemanlı tuple için virgül önemli
            return {"message": f"ISBN {isbn} numaralı kitap başarıyla silindi.", "isbn": isbn}
        else:
            raise HTTPException(status_code=404, detail=f"ISBN {isbn} numaralı kitap bulunamadı veya silinemedi.")

    def list_books(self):
        query = "SELECT title, author, isbn FROM books"
        rows = self.db.fetch_all(query)
        return [Book(row[0], row[1], row[2]) for row in rows]

    def find_book(self, isbn: str):
        query = "SELECT title, author, isbn FROM books WHERE isbn = ?"
        row = self.db.fetch_one(query, (isbn,))
        if row:
            return Book(row[0], row[1], row[2])
        return None

# --- FastAPI Uygulaması ---

app = FastAPI()

# CORS ayarları
origins = [
    "http://localhost",
    "http://localhost:8000", # Frontend'in çalıştığı port
    # Gelecekteki deployment adresleri buraya eklenebilir
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Kütüphane nesnesini API başlatıldığında bir kere oluşturuyoruz
library = Library()

# Pydantic modeli: POST isteği için ISBN girişi
class BookISBN(BaseModel):
    isbn: str

@app.get("/")
def read_root():
    return {"message": "Kütüphane API'sine hoş geldiniz!"}

@app.get("/books")
def get_books():
    """
    Kütüphanedeki tüm kitapların listesini döndürür.
    """
    return [book.to_dict() for book in library.list_books()]

@app.post("/books")
def create_book(book_isbn: BookISBN):
    """
    Yeni bir kitabı ISBN numarası ile kütüphaneye ekler.
    Kitap bilgileri Open Library API'den çekilir.
    """
    try:
        new_book = library.add_book(book_isbn.isbn)
        return {"message": "Kitap başarıyla eklendi!", "book": new_book.to_dict()}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kitap eklenirken beklenmeyen bir hata oluştu: {e}")

@app.delete("/books/{isbn}")
def delete_book(isbn: str):
    """
    Belirli bir ISBN numarasına sahip kitabı kütüphaneden siler.
    """
    try:
        result = library.remove_book(isbn)
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kitap silinirken beklenmeyen bir hata oluştu: {e}")


