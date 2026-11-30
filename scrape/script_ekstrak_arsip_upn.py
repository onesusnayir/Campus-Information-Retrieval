import requests
import json
import time
import re
import gdown

from urllib.parse import urlparse, unquote
from datetime import datetime
from bs4 import BeautifulSoup
from pathlib import Path

# Session requests
session = requests.Session()

session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
})

# Daftar file HTML yang akan diekstrak
html_files = [
    Path("arsip_upn.html")
]

DOWNLOAD_DIR = Path("../file")
DOWNLOAD_DIR.mkdir(exist_ok=True)

# File output
collection_file = Path("collection.json")

data = []
import re
from datetime import datetime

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

def extract_date(text):
    match = re.search(r'(\d{2} \w+ \d{4})', text)

    if not match:
        return None

    date_str = match.group(1)

    months = {
        "Januari": "January",
        "Februari": "February",
        "Maret": "March",
        "April": "April",
        "Mei": "May",
        "Juni": "June",
        "Juli": "July",
        "Agustus": "August",
        "September": "September",
        "Oktober": "October",
        "November": "November",
        "Desember": "December"
    }

    for indo, eng in months.items():
        date_str = date_str.replace(indo, eng)

    date = datetime.strptime(date_str, "%d %B %Y")

    return f"{date.day} {date.strftime('%B %Y')}"

# Ekstraksi setiap file HTML
for html_file in html_files:

    if not html_file.exists():
        print(f"File tidak ditemukan: {html_file}")
        continue

    print(f"Memproses: {html_file}")

    with open(html_file, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    container = soup.find("ul", class_="list-group")

    if not container:
        continue

    rows = container.find_all(
        "li",
        class_="event-details list-group-item file-pdf",
        recursive=False
    )

    for row in rows:

        anchor = row.find("a", href=True)

        if not anchor:
            continue

        heading = anchor.find("h4")

        if not heading:
            continue

        nama_dokumen = heading.get_text(strip=True)
        link_dokumen = anchor["href"]

        kategori_dokumen = ""
        tanggal = ""

        date_list = row.find(
            "ul",
            class_="list-inline font-12 mb-10 mt-10"
        )

        try:
            # Fetch halaman
            response = session.get(link_dokumen, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            containers = soup.find_all(
                "div",
                class_="event-content pull-left flip"
            )

            tanggal_list = []

            for container in containers:

                date_span = container.find(
                    "span",
                    class_="mb-10 mr-10 font-14",
                    recursive=False
                )

                if date_span:
                    tanggal = date_span.get_text(strip=True)
                    tanggal_list.append(tanggal)

            tanggal = (
                tanggal_list[0] if tanggal_list else None
            )

            tanggal = extract_date(tanggal)

            print(f"    Tanggal List: {tanggal_list}")
            print(f"    Tanggal: {tanggal}")

        except requests.RequestException as error:
            print(f"    Gagal mengakses halaman: {error}")

        except Exception as error:
            print(f"    Terjadi kesalahan: {error}")

        # Ekstrak Nama file dan Download File
        ul = row.select_one(
            "ul.list-inline.font-12.mb-10.mt-10"
        )

        link = None

        if ul:
            li_items = ul.find_all("li", recursive=False)

            if len(li_items) >= 2:
                anchor = li_items[1].find("a", href=True)

                if anchor:
                    url = (
                        anchor.get("data-downloadurl")
                        or anchor.get("href")
                    )

                    filepath = download_file(url)

                    data.append({
                        "nama_dokumen": nama_dokumen,
                        "link_dokumen": link_dokumen,
                        "kategori_dokumen": kategori_dokumen,
                        "tanggal": tanggal,
                        "download_url": url,
                        "file_path": filepath,
                        "download_status": "success" if filepath else "failed"
                    })
        print("    Menunggu 20 detik...\n")
        time.sleep(20)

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

print(f"Berhasil mengekstrak {len(data)} dokumen baru.")
print(f"Total dokumen dalam collection: {len(unique_collection)}")
print(f"Dokumen duplikat dilewati: {len(collection) - len(unique_collection)}")
