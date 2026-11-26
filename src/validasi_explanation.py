import re

# Konfigurasi
POLA_ID_ATURAN = re.compile(r"^R\d+$")


# Cleaning Sitasi dan Aturan
def bersihkan_sitasi(daftar_sitasi, peta_chunk):
    if isinstance(daftar_sitasi, str):
        daftar_sitasi = [daftar_sitasi]
    if not isinstance(daftar_sitasi, list):
        return []
    hasil = []
    for id_chunk in daftar_sitasi:
        id_chunk = str(id_chunk).strip(" []")
        if id_chunk in peta_chunk and id_chunk not in hasil:
            hasil.append(id_chunk)
    return hasil


def bersihkan_aturan(aturan, id_aturan_valid):
    daftar = aturan if isinstance(aturan, list) else [aturan]
    for item in daftar:
        if not isinstance(item, str):
            continue
        item = item.strip().upper()
        if not POLA_ID_ATURAN.match(item):
            continue
        if id_aturan_valid and item not in id_aturan_valid:
            continue
        return item
    return None


# Validasi Langkah Penalaran
def validasi_langkah(langkah, peta_chunk, id_aturan_valid):
    if not isinstance(langkah, dict):
        return None
    klaim = str(langkah.get("klaim") or "").strip()
    if not klaim:
        return None

    sitasi = bersihkan_sitasi(langkah.get("sitasi"), peta_chunk)
    if not sitasi:
        return None

    return {
        "klaim": klaim,
        "sitasi": sitasi,
        "aturan": bersihkan_aturan(langkah.get("aturan"), id_aturan_valid),
    }


# Validasi Jawaban
def validasi_jawaban(hasil, chunk_terambil, id_aturan_valid):
    # Filter Langkah
    peta_chunk = {chunk["id"]: chunk for chunk in chunk_terambil}
    langkah_valid = []
    for langkah in hasil["langkah_penalaran"]:
        bersih = validasi_langkah(langkah, peta_chunk, id_aturan_valid)
        if bersih is not None:
            langkah_valid.append(bersih)

    # Ambil Sitasi
    sitasi = []
    for langkah in langkah_valid:
        for id_chunk in langkah["sitasi"]:
            if id_chunk not in sitasi:
                sitasi.append(id_chunk)

    return {
        "jawaban": hasil["jawaban"],
        "abstain": hasil["abstain"],
        "sitasi": sitasi,
        "langkah_penalaran": langkah_valid,
    }
