import json

import llm
import prompt
import validasi_explanation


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
    # Prompt
    semua_aturan = prompt.muat_aturan()
    daftar_aturan = prompt.pilih_aturan_kandidat(pertanyaan, chunk_terambil, semua_aturan)
    pesan = prompt.buat_pesan_pengguna(pertanyaan, chunk_terambil, daftar_aturan)

    # Request dan Validasi
    hasil = minta_jawaban(pesan)
    if hasil is None:
        return {
            "jawaban": "Keluaran model bukan JSON yang valid.",
            "abstain": True,
            "sitasi": [],
            "langkah_penalaran": [],
        }
    return validasi_explanation.validasi_jawaban(hasil, chunk_terambil, set(semua_aturan))
