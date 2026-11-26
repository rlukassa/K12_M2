import json

import llm
import prompt


# Format Output Model
def rapikan_hasil(data):
    jawaban = data.get("jawaban")
    langkah = data.get("langkah_penalaran")
    return {
        "jawaban": str(jawaban).strip() if jawaban is not None else "",
        "abstain": bool(data.get("abstain")),
        "sitasi": data.get("sitasi") or [],
        "langkah_penalaran": langkah if isinstance(langkah, list) else [],
    }


# Generate Jawaban
def buat_jawaban(pertanyaan, chunk_terambil):
    # Prompt
    semua_aturan = prompt.muat_aturan()
    daftar_aturan = prompt.pilih_aturan_kandidat(pertanyaan, chunk_terambil, semua_aturan)
    pesan = prompt.buat_pesan_pengguna(pertanyaan, chunk_terambil, daftar_aturan)

    # Request Jawaban
    teks = llm.chat(prompt.PESAN_SISTEM, pesan, format_json=True)
    return rapikan_hasil(json.loads(teks))
