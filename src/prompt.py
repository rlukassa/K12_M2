PESAN_SISTEM = """Kamu adalah asisten tanya jawab yang hanya boleh menjawab berdasarkan KONTEKS dari korpus.
Jangan memakai pengetahuan umum di luar KONTEKS, walaupun kamu merasa tahu jawabannya.

Aturan menjawab:
1. Susun penalaran menjadi beberapa langkah. Setiap langkah berisi satu klaim yang didukung oleh chunk di KONTEKS.
2. Isi "sitasi" pada setiap langkah dengan ID chunk persis seperti label di KONTEKS, misalnya S1_c03. Jangan mengarang ID chunk.
3. Jika langkah memakai suatu aturan, isi "aturan" dengan tepat satu ID aturan, misalnya R7. Jika tidak ada, isi null.
4. Kolom "sitasi" di luar langkah berisi gabungan seluruh ID chunk yang disitasi pada langkah penalaran.
5. Jika KONTEKS tidak memuat informasi yang cukup untuk menjawab, isi "abstain" dengan true, tulis alasan penolakan di "jawaban", lalu kosongkan "sitasi" dan "langkah_penalaran".
6. Tulis "jawaban" dalam bahasa Indonesia secara singkat dan langsung.

Keluarkan HANYA satu objek JSON dengan format berikut, tanpa teks lain.
{
  "jawaban": "jawaban singkat, atau alasan penolakan jika abstain",
  "abstain": false,
  "sitasi": ["S1_c03"],
  "langkah_penalaran": [
    {"klaim": "satu langkah penalaran", "sitasi": ["S1_c03"], "aturan": "R7"}
  ]
}"""


def format_konteks(chunk_terambil):
    bagian = []
    for chunk in chunk_terambil:
        judul = chunk.get("judul")
        kepala = f"[{chunk['id']}] {judul}" if judul else f"[{chunk['id']}]"
        bagian.append(f"{kepala}\n{chunk['teks']}")
    return "\n\n".join(bagian)


def buat_pesan_pengguna(pertanyaan, chunk_terambil):
    id_chunk = ", ".join(chunk["id"] for chunk in chunk_terambil)
    return (
        f"KONTEKS:\n{format_konteks(chunk_terambil)}\n\n"
        f"ID chunk yang boleh disitasi: {id_chunk}\n\n"
        f"PERTANYAAN: {pertanyaan}"
    )
