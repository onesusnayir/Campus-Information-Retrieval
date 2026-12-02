# Campus Information Retrieval

**Campus Information Retrieval** adalah projek Ujian Akhir Semester (UAS) Mata Perkuliahan Temu Kembali Informasi (*Information Retrieval*) yang membangun sistem pencarian dokumen akademik berbasis web menggunakan metode **Boolean Retrieval** dan **Vector Space Model (VSM)**.

## Sumber Data

Data yang digunakan pada projek ini berasal dari dokumen Universitas Pembangunan Nasional Veteran Jakarta (UPNVJ) yang di-scrape dari halaman:

1. [e-Dokumen Akademik FIK](https://new-fik.upnvj.ac.id/e-dokumen/edokumen-akademik/)
2. [e-Dokumen Laporan Survei](https://new-fik.upnvj.ac.id/e-dokumen/e-dokumen-laporan-survei/)
3. [Renstra](https://new-fik.upnvj.ac.id/renstra/)
4. [Klasifikasi Arsip: Lainnya](https://www.upnvj.ac.id/id/e-arsip/category/lainnya.html)
5. [Klasifikasi Arsip: Peraturan Rektor](https://www.upnvj.ac.id/id/e-arsip/category/peraturan-rektor.html)

Total terdapat **100 dokumen** yang terindeks (dengan **740 term** pada *inverted index*).

## Kode Backend
Kode sumber backend dapat diakses melalui repositori GitHub berikut:

[Link GitHub Backend](https://github.com/onesusnayir/Campus-Information-Retrieval-Backend)

## Fitur Utama

- **Tampilan Dokumen Awal**: Memuat seluruh koleksi dokumen secara otomatis ketika halaman dibuka tanpa query.
- **Boolean Retrieval**: Pencarian dokumen menggunakan operator logika (`AND`, `OR`, `NOT`) dan tanda kurung.
- **Vector Space Model (VSM)**: Pencarian dokumen berdasarkan relevansi (*TF-IDF* & *Cosine Similarity*) lengkap dengan skor kemiripan dan opsi jumlah hasil (**Top 5** / **Top 10**).
- **Sinkronisasi URL Query**: Parameter `query`, `method`, dan `topK` tersimpan pada URL sehingga hasil pencarian dapat dimuat ulang secara langsung.

## Struktur Proyek

```text
Project-IR/
├── index.html                          # Halaman utama aplikasi web
├── styles.css                          # Styling antarmuka pengguna
├── app.js                              # Inisialisasi aplikasi dan event listener
├── assets/
│   └── logo-upnvj.png                  # Logo UPNVJ
├── js/
│   ├── display.js                      # Render hasil pencarian & pembaruan UI metode
│   ├── get-all-docs.js                 # Fetch seluruh dokumen awal (/api/documents)
│   ├── params.js                       # Manajemen parameter pencarian pada URL
│   └── search.js                       # Fetch pencarian (/api/search/boolean & /api/search/vsm)
├── database/
│   ├── collection.json                 # Koleksi dokumen hasil pra-pemrosesan
│   ├── index_metadata.json             # Metadata indeks (jumlah dokumen, term, panjang dokumen)
│   ├── inverted_index.json             # Inverted index beserta nilai DF, IDF, dan TF-IDF
│   └── membuat_inverted_index.py       # Script Python untuk membangun inverted index
└── scrape/
    ├── arsip_upn.html                  # Halaman HTML sumber arsip UPNVJ
    ├── dokumen_akademik.html           # Halaman HTML sumber e-Dokumen Akademik FIK
    ├── dokumen_renstra.html            # Halaman HTML sumber Renstra FIK
    ├── dokumen_survei.html             # Halaman HTML sumber Laporan Survei FIK
    ├── collection.json                 # Hasil gabungan ekstraksi dokumen
    ├── script_ekstrak_arsip_upn.py     # Script ekstraksi arsip UPNVJ
    └── script_ekstrak_dokumen_akademik.py # Script ekstraksi dokumen akademik, renstra & survei
```

## Endpoint API (Backend)

Frontend berkomunikasi dengan backend REST API lokal pada `http://127.0.0.1:5000` dengan menjalankan projek [Link GitHub Backend](https://github.com/onesusnayir/Campus-Information-Retrieval-Backend)

atau melalui API yang telah kami hosting pada link berikut [Link API Backend](https://campus-information-retrieval-backen.vercel.app/)

| Endpoint | Method | Keterangan |
|---|---|---|
| `/api/documents` | `GET` | Mengambil seluruh dokumen untuk tampilan awal. |
| `/api/search/boolean?query=...` | `GET` | Pencarian menggunakan metode Boolean Retrieval. |
| `/api/search/vsm?query=...&topK=...` | `GET` | Pencarian menggunakan metode Vector Space Model (VSM). |

## Library yang Digunakan

### Scraping & Indexing (Python)

| Library | Keterangan |
|---|---|
| `requests` | Mengirim HTTP request untuk mengambil konten halaman web dan mengunduh file dokumen. |
| `gdown` | Mengunduh file dokumen yang di-host di Google Drive. |
| `json` | Membaca dan menyimpan data dalam format JSON. |
| `time` | Mengatur jeda waktu antar-request selama proses pengumpulan data. |
| `re` | Melakukan pencarian, pencocokan, dan pembersihan teks menggunakan Regular Expression. |
| `datetime` | Mengelola dan memformat tanggal dokumen. |
| `urllib.parse` (`urlparse`, `unquote`) | Mem-parsing URL sumber dan mendekode nama file unduhan. |
| `beautifulsoup4` (`BeautifulSoup`) | Mem-parsing dokumen HTML dan mengekstrak informasi dari elemen halaman web. |
| `pathlib` (`Path`) | Mengelola lokasi, direktori, dan akses file. |
| `math` | Menyediakan fungsi matematika untuk perhitungan IDF dan TF-IDF. |
| `nltk` | Menyediakan kamus *stopwords* bahasa Indonesia. |
| `Sastrawi` | Melakukan *stemming* kata berimbuhan bahasa Indonesia menjadi kata dasar. |
| `collections` (`Counter`, `defaultdict`) | Menghitung frekuensi kemunculan term dan membangun struktur *inverted index*. |

### Frontend (Web Application)

Aplikasi web dibangun menggunakan **HTML5**, **CSS3**, dan **Vanilla JavaScript (ES Modules)** dengan `Fetch API` tanpa framework maupun library eksternal tambahan di sisi klien.

---

## Web Scraping & Indexing

Bagian ini menjelaskan persiapan environment Python, alur proses *scraping* dokumen, hingga pembuatan file database di dalam folder `./database`.

### 1. Persiapan Environment Python

**Persyaratan:**
- Python 3.10 atau lebih baru
- `pip`

**Clone repository & buat virtual environment:**

```bash
git clone <repository-url>
cd Project-IR
```

Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Instalasi dependencies:**

```bash
pip install requests beautifulsoup4 gdown nltk Sastrawi
```

### 2. Alur Web Scraping (`./scrape`)

Proses *scraping* dilakukan secara bertahap menggunakan dua script Python di dalam folder `scrape/` yang membaca file HTML hasil unduhan halaman web:

1. **Ekstraksi Arsip UPNVJ (`scrape/script_ekstrak_arsip_upn.py`)**:
   - Membaca `scrape/arsip_upn.html` dan mem-parsing daftar item dokumen pada elemen `ul.list-group` (`li.event-details.list-group-item.file-pdf`).
   - Mengambil judul (`nama_dokumen` dari tag `<h4>`) dan URL halaman detail (`link_dokumen`).
   - Mengakses halaman detail dokumen menggunakan `requests.Session()` untuk mengambil tanggal terbit (`div.event-content` -> `span.mb-10.mr-10.font-14`), lalu mengonversi nama bulan bahasa Indonesia ke format standar melalui `extract_date()`.
   - Mengambil URL unduhan (`data-downloadurl` atau `href`) dan mengunduh file dokumen dengan jeda **20 detik** antar-request (`time.sleep(20)`).

2. **Ekstraksi Dokumen Akademik, Renstra & Survei (`scrape/script_ekstrak_dokumen_akademik.py`)**:
   - Membaca tiga file HTML sekaligus: `dokumen_akademik.html`, `dokumen_renstra.html`, dan `dokumen_survei.html`.
   - Mem-parsing setiap baris tabel (`<tr>`) untuk mengekstrak:
     - `nama_dokumen` dan `link_dokumen` dari kolom `td.__dt_col_0`,
     - `kategori_dokumen` dari kolom `td.__dt_col_1`,
     - `tanggal` pembaruan dari kolom `td.__dt_col_2` (`span.__dt_update_date`),
     - URL unduhan dari `td.__dt_col_download_link a.wpdm-download-link`.
   - Mengunduh file dokumen dengan jeda **10 detik** antar-dokumen (`time.sleep(10)`).

3. **Penanganan Unduhan Multi-Sumber (`download_file` & `get_download_url`)**:
   - **Google Drive**: Diunduh menggunakan `gdown.download()`, lalu diperiksa *header signature* (`%PDF-`) untuk menentukan ekstensi `.pdf` atau `.bin`.
   - **Google Docs / Slides**: URL otomatis dikonversi ke endpoint ekspor PDF (`/export?format=pdf` atau `/export/pdf`).
   - **Direct Download**: Diunduh secara *streaming* via `requests`, melewati respons bertipe `text/html`, serta mengambil nama file dari header `Content-Disposition` atau path URL.

4. **Penggabungan & Deduplikasi (`scrape/collection.json`)**:
   - Kedua script membaca `scrape/collection.json` (jika sudah ada), menggabungkan hasil baru dengan data lama, lalu menyaring duplikasi berdasarkan `link_dokumen`.
   - Setiap entri disimpan dengan atribut `nama_dokumen`, `link_dokumen`, `kategori_dokumen`, `tanggal`, `download_url`, `file_path`, dan `download_status` (`"success"` / `"failed"`).

**Cara menjalankan script scraping:**

```bash
cd scrape
python script_ekstrak_arsip_upn.py
python script_ekstrak_dokumen_akademik.py
```

### 3. Alur Pembuatan File di `./database` (`database/membuat_inverted_index.py`)

Setelah `scrape/collection.json` tersedia (dan memiliki field `konten`), script `database/membuat_inverted_index.py` dijalankan untuk menghasilkan tiga file utama di folder `database/`:

1. **Penyaringan & Penomoran Koleksi**:
   - Membaca `../scrape/collection.json` dan menyaring dokumen yang valid (`download_status != "failed"` dan memiliki `konten`).
   - Merapikan spasi berlebih dan baris baru (`\s+`) pada `nama_dokumen` menggunakan `preprocess_collection()`.
   - Memberikan ID unik berurutan untuk setiap dokumen (`D1`, `D2`, ..., `D100`).

2. **Preprocessing Teks (`preprocess()`)**:
   - **Case Folding**: Mengubah seluruh teks `nama_dokumen` menjadi huruf kecil.
   - **Pembersihan Karakter**: Menghapus karakter selain huruf dan angka (`[^a-z0-9\s]`).
   - **Tokenization**: Memecah teks menjadi daftar kata (*tokens*).
   - **Stopword Removal**: Menghapus kata umum bahasa Indonesia menggunakan kamus `nltk.corpus.stopwords("indonesian")`.
   - **Stemming**: Mengubah kata berimbuhan menjadi kata dasar menggunakan `Sastrawi` (`StemmerFactory`).

3. **Pembangunan Inverted Index & Perhitungan TF-IDF**:
   - Menghitung frekuensi kemunculan tiap term per dokumen (**TF**) menggunakan `Counter` serta mencatat panjang token dokumen (`document_lengths`).
   - Untuk setiap term, menghitung:
     - **DF** (*Document Frequency*): jumlah dokumen yang mengandung term tersebut.
     - **IDF** (*Inverse Document Frequency*): $\log_{10}(\text{total\_documents} / \text{df})$.
     - **TF-IDF**: $\text{tf} \times \text{idf}$ untuk setiap dokumen pada `posting_list` (dibulatkan hingga 6 desimal).

4. **File Output yang Dihasilkan di `./database`**:
   - `database/collection.json`: Daftar dokumen bersih beserta `doc_id` yang siap digunakan oleh sistem pencarian.
   - `database/inverted_index.json`: Pemetaan setiap term ke nilai `df`, `idf`, dan `posting_list` (`doc_id`, `tf`, `tfidf`).
   - `database/index_metadata.json`: Metadata statistik indeks berisi `total_documents`, `total_terms`, `average_document_length`, dan `document_lengths` tiap dokumen.

**Cara menjalankan script indexing:**

```bash
cd database
python membuat_inverted_index.py
```

---

## Menjalankan Aplikasi Web

Bagian ini menjelaskan langkah menjalankan antarmuka web aplikasi pencarian dokumen.

> **Catatan:**
Aplikasi telah di-hosting sehingga dapat diakses secara langsung melalui tautan berikut [Link Web App](https://onesusnayir.github.io/Campus-Information-Retrieval/). Pengguna dapat langsung mengakses aplikasi tanpa perlu mengikuti langkah-langkah instalasi dan konfigurasi di bawah ini.

Namun, jika pengguna ingin menjalankan aplikasi secara lokal, silakan mengikuti persyaratan dan langkah-langkah berikut.

**Persyaratan:**
- Server backend API sudah berjalan pada `http://127.0.0.1:5000`
- Web browser modern (Google Chrome, Firefox, Edge, atau sejenisnya)
- Visual Studio Code beserta ekstensi **Live Server**

**Langkah-langkah:**

1. Pastikan server backend API aktif dan melayani endpoint `/api/documents`, `/api/search/boolean`, dan `/api/search/vsm` di `http://127.0.0.1:5000`.
2. Buka folder proyek (`Project-IR`) menggunakan **Visual Studio Code**.
3. Instal ekstensi **Live Server** jika belum terpasang.
4. Buka file `index.html`, klik kanan pada editor, lalu pilih **Open with Live Server**.
5. Halaman web akan terbuka di browser dan otomatis memuat seluruh dokumen dari `GET http://127.0.0.1:5000/api/documents`.

> **Catatan:** Aplikasi frontend menggunakan ES Modules (`type="module"`) dan `fetch()` untuk berkomunikasi dengan backend API lokal. Jalankan melalui server lokal seperti Live Server agar tidak terblokir oleh pembatasan CORS maupun modul JavaScript pada protokol `file://`.
