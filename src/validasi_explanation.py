import re

# Konfigurasi
POLA_ID_ATURAN = re.compile(r"^R\d+$")
AMBANG_KUTIPAN = 0.5  # minimal separuh kata cocok


# Cek Kutipan
def ambil_kata(teks):
    return set(re.findall(r"[a-z0-9]+", str(teks).lower()))


def kutipan_didukung(kutipan, teks_chunk):
    kata_kutipan = ambil_kata(kutipan)
    if not kata_kutipan:
        return False
    kata_chunk = ambil_kata(teks_chunk)
    rasio = len(kata_kutipan & kata_chunk) / len(kata_kutipan)
    return rasio >= AMBANG_KUTIPAN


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

    # Sitasi yang Didukung Kutipan
    bukti = langkah.get("kutipan") or klaim
    sitasi = []
    for id_chunk in bersihkan_sitasi(langkah.get("sitasi"), peta_chunk):
        if kutipan_didukung(bukti, peta_chunk[id_chunk]["teks"]):
            sitasi.append(id_chunk)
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
