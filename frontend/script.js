document.addEventListener('DOMContentLoaded', () => {
    const isbnInput = document.getElementById('isbnInput');
    const addBookBtn = document.getElementById('addBookBtn');
    const addBookMessage = document.getElementById('addBookMessage');
    const bookList = document.getElementById('bookList');

    const API_BASE_URL = 'http://localhost:8080'; // Docker port

    // Kitapları listeleme fonksiyonu
    async function fetchBooks() {
        try {
            const response = await fetch(`${API_BASE_URL}/books`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const books = await response.json();
            bookList.innerHTML = ''; // Listeyi temizle
            if (books.length === 0) {
                bookList.innerHTML = '<li>Kütüphanede henüz kitap bulunmamaktadır.</li>';
                return;
            }
            books.forEach(book => {
                const li = document.createElement('li');
                li.innerHTML = `
                    <span>"${book.title}" by ${book.author} (ISBN: ${book.isbn})</span>
                    <button data-isbn="${book.isbn}">Sil</button>
                `;
                bookList.appendChild(li);
            });
        } catch (error) {
            console.error('Kitaplar yüklenirken hata oluştu:', error);
            bookList.innerHTML = `<li class="message error">Kitaplar yüklenemedi: ${error.message}</li>`;
        }
    }

    // Kitap ekleme fonksiyonu
    addBookBtn.addEventListener('click', async () => {
        const isbn = isbnInput.value.trim();
        if (!isbn) {
            addBookMessage.className = 'message error';
            addBookMessage.textContent = 'Lütfen bir ISBN numarası girin.';
            return;
        }

        addBookMessage.className = 'message';
        addBookMessage.textContent = 'Kitap ekleniyor...';

        try {
            const response = await fetch(`${API_BASE_URL}/books`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ isbn: isbn }),
            });

            const data = await response.json();

            if (response.ok) {
                addBookMessage.className = 'message success';
                addBookMessage.textContent = data.message || 'Kitap başarıyla eklendi!';
                isbnInput.value = ''; // Input'u temizle
                fetchBooks(); // Listeyi güncelle
            } else {
                addBookMessage.className = 'message error';
                addBookMessage.textContent = data.detail || data.message || 'Kitap eklenirken bir hata oluştu.';
            }
        } catch (error) {
            console.error('Kitap eklenirken hata oluştu:', error);
            addBookMessage.className = 'message error';
            addBookMessage.textContent = `Kitap eklenemedi: ${error.message}`;
        }
    });

    // Kitap silme fonksiyonu (event delegation)
    bookList.addEventListener('click', async (event) => {
        if (event.target.tagName === 'BUTTON' && event.target.textContent === 'Sil') {
            const isbnToDelete = event.target.dataset.isbn;
            if (confirm(`ISBN ${isbnToDelete} numaralı kitabı silmek istediğinizden emin misiniz?`)) {
                try {
                    const response = await fetch(`${API_BASE_URL}/books/${isbnToDelete}`, {
                        method: 'DELETE',
                    });

                    const data = await response.json();

                    if (response.ok) {
                        alert(data.message || 'Kitap başarıyla silindi!');
                        fetchBooks(); // Listeyi güncelle
                    } else {
                        alert(data.detail || data.message || 'Kitap silinirken bir hata oluştu.');
                    }
                } catch (error) {
                    console.error('Kitap silinirken hata oluştu:', error);
                    alert(`Kitap silinemedi: ${error.message}`);
                }
            }
        }
    });

    // Sayfa yüklendiğinde kitapları getir
    fetchBooks();
});


