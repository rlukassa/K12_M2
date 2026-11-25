import json

import config

PATH_ATURAN = config.ROOT / "data" / "aturan.json"

PESAN_SISTEM = """Kamu adalah asisten tanya jawab yang hanya boleh menjawab berdasarkan KONTEKS dari korpus.
Jangan memakai pengetahuan umum di luar KONTEKS, walaupun kamu merasa tahu jawabannya.

Aturan menjawab:
1. Susun penalaran menjadi beberapa langkah. Setiap langkah berisi satu klaim yang didukung oleh chunk di KONTEKS.
2. Isi "sitasi" pada setiap langkah dengan ID chunk persis seperti label di KONTEKS, misalnya S1_c03. Jangan mengarang ID chunk.
3. Jika langkah memakai suatu aturan, isi "aturan" dengan tepat satu ID dari DAFTAR ATURAN, misalnya R7. Jika tidak ada yang cocok, isi null. Jangan mengarang ID aturan.
4. Jika ada house rule atau aturan khusus di KONTEKS yang berbeda dengan aturan umum, ikuti house rule atau aturan khusus tersebut.
5. Kolom "sitasi" di luar langkah berisi gabungan seluruh ID chunk yang disitasi pada langkah penalaran.
6. Jika KONTEKS tidak memuat informasi yang cukup untuk menjawab, isi "abstain" dengan true, tulis alasan penolakan di "jawaban", lalu kosongkan "sitasi" dan "langkah_penalaran".
7. Tulis "jawaban" dalam bahasa Indonesia secara singkat dan langsung.

Keluarkan HANYA satu objek JSON dengan format berikut, tanpa teks lain.
{
  "jawaban": "jawaban singkat, atau alasan penolakan jika abstain",
  "abstain": false,
  "sitasi": ["S1_c03"],
  "langkah_penalaran": [
    {"klaim": "satu langkah penalaran", "sitasi": ["S1_c03"], "aturan": "R7"}
  ]
}"""


def muat_aturan(path=PATH_ATURAN):
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        daftar = json.load(f)
    return {aturan["id"]: aturan for aturan in daftar if "id" in aturan}


def format_konteks(chunk_terambil):
    bagian = []
    for chunk in chunk_terambil:
        judul = chunk.get("judul")
        kepala = f"[{chunk['id']}] {judul}" if judul else f"[{chunk['id']}]"
        bagian.append(f"{kepala}\n{chunk['teks']}")
    return "\n\n".join(bagian)


def format_daftar_aturan(daftar_aturan):
    if not daftar_aturan:
        return "(tidak ada daftar aturan, isi aturan dengan null)"
    return "\n".join(f"{aturan['id']}: {aturan.get('teks', '')}" for aturan in daftar_aturan)


def buat_pesan_pengguna(pertanyaan, chunk_terambil, daftar_aturan):
    id_chunk = ", ".join(chunk["id"] for chunk in chunk_terambil)
    return (
        f"KONTEKS:\n{format_konteks(chunk_terambil)}\n\n"
        f"DAFTAR ATURAN:\n{format_daftar_aturan(daftar_aturan)}\n\n"
        f"ID chunk yang boleh disitasi: {id_chunk}\n\n"
        f"PERTANYAAN: {pertanyaan}"
    )
