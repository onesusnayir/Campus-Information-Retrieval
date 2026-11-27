import requests
import json
import time
import re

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

# File output
collection_file = Path("collection.json")

data = []
import re
from datetime import datetime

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

        data.append({
            "nama_dokumen": nama_dokumen,
            "link_dokumen": link_dokumen,
            "kategori_dokumen": kategori_dokumen,
            "tanggal": tanggal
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
