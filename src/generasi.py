import json

import llm
import prompt
import validasi_explanation

# Konfigurasi
AMBANG_SKOR = 0.70
JUMLAH_PERCOBAAN = 2
MIN_KATA_ALASAN = 3

ALASAN_BUKTI_KURANG = "Korpus tidak memuat bukti yang cukup untuk menjawab pertanyaan ini."
ALASAN_TIDAK_TERDUKUNG = "Sistem tidak dapat menyusun jawaban yang didukung sitasi dari korpus."
PENANDA_PENOLAKAN = ("konteks tidak", "tidak ada informasi", "tidak memuat informasi", "informasi tidak tersedia")


# Output Abstain
def hasil_abstain(alasan):
    return {"jawaban": alasan, "abstain": True, "sitasi": [], "langkah_penalaran": []}


def ambil_alasan(jawaban):
    if len(jawaban.split()) < MIN_KATA_ALASAN:
        return ALASAN_BUKTI_KURANG
    return jawaban


# Cek Penolakan Model
def jawaban_menolak(jawaban):
    teks = jawaban.strip().lower()
    return teks.startswith(PENANDA_PENOLAKAN)  # hanya penolakan jika jawaban dibuka dengan penanda


# Cek Skor Retrieval
def skor_cukup(chunk_terambil):
    daftar_skor = [chunk["skor"] for chunk in chunk_terambil if isinstance(chunk.get("skor"), (int, float))]
    if not daftar_skor:
        return True  # skor tidak tersedia
    return max(daftar_skor) >= AMBANG_SKOR


# Format Output Model
def parse_json(teks):
    try:
        return json.loads(teks)
    except json.JSONDecodeError:
        pass
    awal = teks.find("{")  # buang teks di luar objek
    akhir = teks.rfind("}")
    if awal == -1 or akhir <= awal:
        return None
    try:
        return json.loads(teks[awal:akhir + 1])
    except json.JSONDecodeError:
        return None


def ubah_ke_bool(nilai):
    if isinstance(nilai, str):
        return nilai.strip().lower() in ("true", "ya", "yes")
    return bool(nilai)


def rapikan_hasil(data):
    if not isinstance(data, dict):
        return None
    jawaban = data.get("jawaban")
    langkah = data.get("langkah_penalaran")
    return {
        "jawaban": str(jawaban).strip() if jawaban is not None else "",
        "abstain": ubah_ke_bool(data.get("abstain")),
        "sitasi": data.get("sitasi") or [],
        "langkah_penalaran": langkah if isinstance(langkah, list) else [],
    }


# Model Call
def minta_jawaban(pesan_pengguna):
    teks = llm.chat(prompt.PESAN_SISTEM, pesan_pengguna, format_json=True)
    return rapikan_hasil(parse_json(teks))


# Generate Jawaban
def buat_jawaban(pertanyaan, chunk_terambil):
    if not chunk_terambil or not skor_cukup(chunk_terambil):
        return hasil_abstain(ALASAN_BUKTI_KURANG)

    # Prompt
    semua_aturan = prompt.muat_aturan()
    daftar_aturan = prompt.pilih_aturan_kandidat(pertanyaan, chunk_terambil, semua_aturan)
    pesan_awal = prompt.buat_pesan_pengguna(pertanyaan, chunk_terambil, daftar_aturan)
    id_aturan_valid = set(semua_aturan)

    # Retry dan Validasi
    pesan = pesan_awal
    for _ in range(JUMLAH_PERCOBAAN):
        hasil = minta_jawaban(pesan)
        if hasil is None:
            pesan = prompt.buat_pesan_ulang(pesan_awal, "keluarannya bukan JSON yang valid")
            continue
        if hasil["abstain"] or jawaban_menolak(hasil["jawaban"]):
            return hasil_abstain(ambil_alasan(hasil["jawaban"]))

        hasil = validasi_explanation.validasi_jawaban(hasil, chunk_terambil, id_aturan_valid)
        if hasil["jawaban"] and hasil["sitasi"]:
            return hasil
        pesan = prompt.buat_pesan_ulang(
            pesan_awal, "tidak ada langkah penalaran yang didukung kutipan dan sitasi dari KONTEKS"
        )

    return hasil_abstain(ALASAN_TIDAK_TERDUKUNG)
