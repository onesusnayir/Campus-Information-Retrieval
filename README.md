# Campus Information Retrival

**Campus Information Retrieval** adalah projek Ujian Akhir Semester (UAS) Mata Perkuliahan Temu Kembali (Information Retrieval) yang membuat sistem pencarian dokumen akademik.

## Sumber Data
Data yang digunakan pada projek ini berasal dari dokumen yang ada di Universitas Pembangunan Nasional Veteran Jakarta. Data ini di scrape dari halaman:
1. [e-Dokumen Akademik FIK](https://new-fik.upnvj.ac.id/e-dokumen/edokumen-akademik/)
2. [e-Dokumen Laporan Survei](https://new-fik.upnvj.ac.id/e-dokumen/e-dokumen-laporan-survei/)
3. [Renstra](https://new-fik.upnvj.ac.id/renstra/)
4. [Klasifikasi Arsip : Lainnya](https://www.upnvj.ac.id/id/e-arsip/category/lainnya.html)
5. [Klasifikasi Arsip: Peraturan Rektor](https://www.upnvj.ac.id/id/e-arsip/category/peraturan-rektor.html)

Total terdapat 104 Dokumen.

## Library yang digunakan

### Scrapping (Python)
| Library        | Keterangan                                                                                                      |
|----------------|-----------------------------------------------------------------------------------------------------------------|
| requests       | Mengirim HTTP request untuk mengambil konten halaman web dari URL.                                    |
| json           | Membaca dan menyimpan data dalam format JSON.                                                                   |
| time           | Mengatur jeda waktu antar-request selama proses pengumpulan data.                                               |
| re             | Melakukan pencarian, pencocokan, dan manipulasi teks menggunakan Regular Expression.                            |
| datetime       | Mengelola dan memanipulasi data tanggal dan waktu.                                                              |
| BeautifulSoup  | Mem-parsing dokumen HTML dan mengekstrak informasi dari elemen halaman web.                                     |
| Path           | Mengelola lokasi, direktori, dan akses file.                                                                    |
| math           | Menyediakan fungsi matematika untuk perhitungan TF-IDF sistem.                                         |
| nltk           | Menyediakan Kamus Stopwords dalam bahasa indonesia                        |
| Sastrawi | Membuat objek stemmer untuk mengubah kata berimbuhan bahasa Indonesia menjadi kata dasar. |
| Counter        | Menghitung frekuensi kemunculan elemen atau kata dalam suatu kumpulan data.                                     |
| defaultdict    | Menyediakan struktur dictionary dengan nilai default untuk mempermudah pengelompokan dan pengelolaan data.      |

### Sistem (Java Script)
| Library        | Keterangan                                                                                                      |
|----------------|-----------------------------------------------------------------------------------------------------------------|
| Sastrawi | Membuat objek stemmer untuk mengubah kata berimbuhan bahasa Indonesia menjadi kata dasar. |
| nltk           | Menyediakan Kamus Stopwords dalam bahasa indonesia                        |

## Instalasi

Ikuti langkah-langkah berikut untuk menjalankan proyek Campus Information Retrieval.

### 1. Clone Repository

Unduh repository ke komputer lokal:

```bash
git clone <repository-url>
cd <project-folder>
```

### 2. Instalasi Python (Web Scraping)

Python digunakan untuk menjalankan script scraping dan mengumpulkan dokumen akademik.

**Persyaratan:**
- Python 3.10 atau lebih baru
- pip

**Membuat virtual environment:**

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

**Menginstal dependencies:**

```bash
pip install requests beautifulsoup4 nltk Sastrawi
```

**Menjalankan script scraping:**

```bash
python scrape/script_ekstrak_arsip_upn.py
```
```bash
python scrape/script_ekstrak_dokumen_akademik.py
```
hasilnya dapat dilihat dalam file `/scrape/collection.json`

### 3. Menjalankan Web Application (Vanilla JavaScript)

Aplikasi web dikembangkan menggunakan HTML, CSS, dan Vanilla JavaScript tanpa menggunakan framework JavaScript maupun package manager.

**Persyaratan:**
- Web browser modern (Google Chrome, Firefox, atau sejenisnya).
- Visual Studio Code 
- Ekstensi Live Server 

**Langkah-langkah:**

1. Buka folder proyek menggunakan Visual Studio Code.
2. Instal ekstensi Live Server.
3. Buka file HTML utama aplikasi web (`index.html`).
4. Klik kanan pada file tersebut.
5. Pilih **Open with Live Server**.


> **Catatan:** Aplikasi menggunakan `fetch()` untuk membaca file JSON lokal sebagai sumber data dokumen akademik. Oleh karena itu, aplikasi harus dijalankan melalui server lokal seperti Live Server di Visual Studio Code. Membuka file HTML secara langsung melalui browser (`file://`) dapat menyebabkan kegagalan dalam memuat file JSON karena pembatasan keamanan browser.
