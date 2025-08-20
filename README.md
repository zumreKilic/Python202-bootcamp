# Kütüphane Uygulaması

Bu proje, Nesne Yönelimli Programlama (OOP) prensipleriyle geliştirilmiş, harici bir API (Open Library) ile entegre edilmiş, FastAPI kullanarak kendi web API'sine sahip ve verilerini SQLite veritabanında saklayan bir kütüphane uygulamasıdır. Ayrıca, uygulamayı Docker ile kolayca çalıştırabilmek için bir Dockerfile ve basit bir web arayüzü (HTML/CSS/JavaScript) içerir.

## Proje Yapısı

```
.
├── frontend/
│   ├── index.html       # Web arayüzünün iskeleti
│   ├── script.js        # API ile konuşan JavaScript kodu
│   └── style.css        # Arayüzün stilleri
├── api.py               # SQLite kullanan FastAPI backend kodu
├── Dockerfile           # Uygulamamızı container haline getiren tarif
├── requirements.txt     # Gerekli Python kütüphaneleri
└── README.md            # Projeyi nasıl çalıştıracağını anlatan kılavuz
```

## Kurulum ve Çalıştırma

Projeyi çalıştırmak için sisteminizde Docker'ın kurulu olması gerekmektedir.

### Adım 1: Docker İmajını Oluşturma

Projenin ana dizininde (bu `README.md` dosyasının bulunduğu yerde) terminali açın ve aşağıdaki komutu çalıştırın:

```bash
docker build -t library-api .
```

Bu komut, `Dockerfile`'ı kullanarak uygulamanızın Docker imajını oluşturacaktır. Bu işlem biraz zaman alabilir.

### Adım 2: Docker Container'ını Çalıştırma (Backend API)

İmaj başarıyla oluşturulduktan sonra, API sunucusunu bir Docker container'ı olarak başlatmak için aşağıdaki komutu kullanın:

```bash
docker run -p 8080:80 library-api
```

*   `-p 8080:80`: Bu kısım, Docker container'ının 80 numaralı portunu (API'nin çalıştığı port), yerel makinenizin 8080 numaralı portuna yönlendirir. Böylece API'nize `http://localhost:8080` adresinden erişebilirsiniz.
*   Bu komutu çalıştırdıktan sonra terminalde FastAPI'nin başladığına dair mesajları görmelisiniz.

### Adım 3: Frontend Sunucusunu Başlatma

**Yeni bir terminal penceresi açın** (önceki terminalde Docker container'ı çalışmaya devam etmeli).

`frontend` klasörüne gidin ve Python'un basit HTTP sunucusunu başlatın:

```bash
cd frontend
python -m http.server 8000
```

*   Bu komut, web arayüzünüzü `http://localhost:8000` adresinde sunacaktır.

### Adım 4: Uygulamayı Tarayıcıda Açma

Web tarayıcınızı açın ve aşağıdaki adrese gidin:

```
http://localhost:8000
```

Artık web arayüzü üzerinden kütüphanenize kitap ekleyebilir, silebilir ve mevcut kitapları listeleyebilirsiniz. Frontend, arka planda çalışan Docker container'ındaki API ile iletişim kuracaktır.

## API Dokümantasyonu

API'nin interaktif dokümantasyonuna (Swagger UI) aşağıdaki adresten erişebilirsiniz:

```
http://localhost:8080/docs
```

## Sorun Giderme

*   **`docker build` veya `docker run` hataları:** Docker'ın doğru şekilde kurulduğundan ve çalıştığından emin olun.
*   **Frontend API'ye bağlanamıyor:** `docker run` komutunun doğru çalıştığından ve API'nin 8080 portunda dinlediğinden emin olun. Tarayıcınızın geliştirici araçlarındaki (F12) konsolu kontrol ederek ağ hatalarını görebilirsiniz.
*   **`python -m http.server` hatası:** Python'un kurulu olduğundan ve `frontend` klasöründe olduğunuzdan emin olun.

İyi kullanımlar!


