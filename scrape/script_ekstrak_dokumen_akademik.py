
from bs4 import BeautifulSoup
import json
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

        # Simpan hasil ekstraksi
        data.append({
            "nama_dokumen": nama_dokumen,
            "link_dokumen": link_dokumen,
            "kategori_dokumen": ", ".join(kategori),
            "tanggal": tanggal
        })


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