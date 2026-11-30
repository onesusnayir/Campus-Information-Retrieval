import requests
import re
import json
import time
import gdown

from urllib.parse import urlparse, unquote
from bs4 import BeautifulSoup
from pathlib import Path

# Daftar file HTML yang akan diproses
html_files = [
    Path("dokumen_akademik.html"),
    Path("dokumen_renstra.html"),
    Path("dokumen_survei.html")
]

# File collection
collection_file = Path("collection.json")

data = []

DOWNLOAD_DIR = Path("../file")
DOWNLOAD_DIR.mkdir(exist_ok=True)

session = requests.Session()

def get_download_url(url):
    parsed = urlparse(url)
    host = parsed.netloc.lower()

    # Google Docs
    if "docs.google.com" in host:
        match = re.search(r"/document/d/([^/]+)", parsed.path)

        if match:
            file_id = match.group(1)
            return (
                f"https://docs.google.com/document/d/"
                f"{file_id}/export?format=pdf"
            )

        # Google Slides
        match = re.search(r"/presentation/d/([^/]+)", parsed.path)

        if match:
            file_id = match.group(1)
            return (
                f"https://docs.google.com/presentation/d/"
                f"{file_id}/export/pdf"
            )

    # URL biasa atau direct download
    return url

def download_file(url):

    parsed = urlparse(url)
    host = parsed.netloc.lower()

    try:
        # Google Drive
        if host in ["drive.google.com", "www.drive.google.com"]:

            filename = re.sub(
                r'[<>:"/\\|?*\x00-\x1f]',
                "_",
                nama_dokumen
            ).strip(" .")

            if not filename:
                filename = "downloaded_file"

            # Download menggunakan gdown
            output = DOWNLOAD_DIR / f"{filename}.download"

            result = gdown.download(
                url=url,
                output=str(output),
                quiet=False,
                fuzzy=True
            )

            if not result:
                print(f"Gagal download Google Drive: {url}")
                return None

            # Cek apakah file PDF
            with open(output, "rb") as file:
                signature = file.read(5)

            if signature == b"%PDF-":
                filepath = output.with_suffix(".pdf")
            else:
                filepath = output.with_suffix(".bin")

            output.rename(filepath)

            print(f"Berhasil: {filepath}")
            return str(filepath)

        # Google Docs / Slides
        download_url = get_download_url(url)

        response = session.get(
            download_url,
            stream=True,
            timeout=60
        )

        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "text/html" in content_type:
            print(f"Gagal: Server mengembalikan HTML - {url}")
            return None

        content_disposition = response.headers.get(
            "Content-Disposition", ""
        )

        filename_match = re.search(
            r"filename\*=UTF-8''([^;]+)|filename=\"?([^\";]+)",
            content_disposition
        )

        if filename_match:
            filename = unquote(
                filename_match.group(1) or filename_match.group(2)
            )
        else:
            filename = Path(
                unquote(urlparse(response.url).path)
            ).name

        if not filename or Path(filename).stem.lower() in {
            "view", "download", "file"
        }:
            filename = nama_dokumen or "downloaded_file"

        filename = re.sub(
            r'[<>:"/\\|?*\x00-\x1f]',
            "_",
            filename
        )

        filepath = DOWNLOAD_DIR / filename

        counter = 1

        while filepath.exists():
            filepath = DOWNLOAD_DIR / (
                f"{Path(filename).stem}_{counter}"
                f"{Path(filename).suffix}"
            )
            counter += 1

        with open(filepath, "wb") as file:
            for chunk in response.iter_content(8192):
                if chunk:
                    file.write(chunk)

        response.close()

        print(f"Berhasil: {filepath}")
        return str(filepath)

    except Exception as e:
        print(f"Gagal download {url}: {e}")
        return None


    finally:
        if "response" in locals():
            response.close()


# Ekstraksi setiap file HTML
for html_file in html_files:

    if not html_file.exists():
        print(f"File tidak ditemukan: {html_file}")
        continue

    print(f"Memproses: {html_file}")

    with open(html_file, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    # Setiap tr merupakan satu dokumen
    rows = soup.find_all("tr")

    for row in rows:

        # Nama dokumen dan link download
        document_cell = row.find(
            "td",
            class_="__dt_col_0"
        )

        if not document_cell:
            continue

        document_link = document_cell.find("a", href=True)

        if not document_link:
            continue

        nama_dokumen = document_link.get_text(strip=True)
        link_dokumen = document_link["href"]

        # Kategori dokumen
        category_cell = row.find(
            "td",
            class_="__dt_col_1"
        )

        kategori = []

        if category_cell:
            category_links = category_cell.find_all("a")

            kategori = [
                link.get_text(strip=True)
                for link in category_links
                if link.get_text(strip=True)
            ]

        # Tanggal update dokumen
        date_cell = row.find(
            "td",
            class_="__dt_col_2"
        )

        tanggal = None

        if date_cell:
            date_span = date_cell.find(
                "span",
                class_="__dt_update_date"
            )

            if date_span:
                tanggal = date_span.get_text(strip=True)

        # Ekstrak Nama file dan Download File
        download_link = row.select_one(
            "td.__dt_col_download_link a.wpdm-download-link"
        )

        if not download_link:
            continue

        url = (
            download_link.get("data-downloadurl")
            or download_link.get("href")
        )

        filepath = download_file(url)

        # Simpan hasil ekstraksi
        data.append({
            "nama_dokumen": nama_dokumen,
            "link_dokumen": link_dokumen,
            "kategori_dokumen": ", ".join(kategori),
            "tanggal": tanggal,
            "download_url": url,
            "file_path": filepath,
            "download_status": "success" if filepath else "failed"
        })

        print("    Menunggu 10 detik...\n")
        time.sleep(10)


# Baca collection.json jika sudah tersedia
if collection_file.exists():

    with open(collection_file, "r", encoding="utf-8") as file:
        collection = json.load(file)

    if not isinstance(collection, list):
        raise ValueError("Format collection.json harus berupa array/list.")

else:
    collection = []


# Gabungkan data lama dan data baru
collection.extend(data)


# Hilangkan duplikasi berdasarkan link_dokumen
unique_collection = []
seen_links = set()

for item in collection:

    link = item.get("link_dokumen")

    if not link or link in seen_links:
        continue

    seen_links.add(link)
    unique_collection.append(item)


# Simpan kembali collection.json
with open(collection_file, "w", encoding="utf-8") as file:
    json.dump(
        unique_collection,
        file,
        ensure_ascii=False,
        indent=4
    )


# Informasi hasil
print(f"Berhasil mengekstrak {len(data)} dokumen baru.")
print(f"Total dokumen dalam collection: {len(unique_collection)}")
print(f"Dokumen duplikat dilewati: {len(collection) - len(unique_collection)}")