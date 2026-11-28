import json
import re

import config

# Konfigurasi
PATH_ATURAN = config.ROOT / "data" / "aturan.json"
POLA_SEBUT_ATURAN = re.compile(r"\b[Rr](\d+)\b")

# Desain Prompt
PESAN_SISTEM = """Kamu adalah asisten tanya jawab yang hanya boleh menjawab berdasarkan KONTEKS dari korpus.
Jangan memakai pengetahuan umum di luar KONTEKS, walaupun kamu merasa tahu jawabannya.

Aturan menjawab:
1. Periksa dulu apakah KONTEKS memuat informasi yang cukup untuk menjawab PERTANYAAN. Jika tidak, isi "abstain" dengan true, tulis alasan penolakan di "jawaban", lalu kosongkan "sitasi" dan "langkah_penalaran".
2. Jika "jawaban" menyatakan bahwa KONTEKS tidak memuat informasinya, "abstain" wajib bernilai true.
3. Susun penalaran menjadi beberapa langkah. Setiap langkah berisi satu klaim yang didukung oleh chunk di KONTEKS.
4. Isi "sitasi" pada setiap langkah dengan ID chunk persis seperti label di KONTEKS, misalnya S1_c03. Jangan mengarang ID chunk.
5. Isi "kutipan" pada setiap langkah dengan kalimat yang disalin apa adanya dari chunk yang disitasi.
6. Jika langkah memakai suatu aturan, isi "aturan" dengan tepat satu ID dari DAFTAR ATURAN, misalnya R7. Jika tidak ada yang cocok, isi null. Jangan mengarang ID aturan.
7. Jika ada house rule atau aturan khusus di KONTEKS yang berbeda dengan aturan umum, ikuti house rule atau aturan khusus tersebut.
8. Kolom "sitasi" di luar langkah berisi gabungan seluruh ID chunk yang disitasi pada langkah penalaran.
9. Tulis "langkah_penalaran" lebih dulu, lalu tulis "jawaban" sebagai kesimpulan dari langkah tersebut.
10. "jawaban" berisi hasil akhir dalam satu atau dua kalimat bahasa Indonesia, misalnya jumlah, nama, atau ya/tidak beserta alasannya. Jangan mengulang pertanyaan.

Keluarkan HANYA satu objek JSON dengan format berikut, tanpa teks lain.
{
  "abstain": false,
  "langkah_penalaran": [
    {"klaim": "...", "kutipan": "...", "sitasi": ["S1_c03"], "aturan": "R7"}
  ],
  "jawaban": "...",
  "sitasi": ["S1_c03"]
}"""


# Load Aturan
def muat_aturan(path=PATH_ATURAN):
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        daftar = json.load(f)
    return {aturan["id"]: aturan for aturan in daftar if "id" in aturan}


def nomor_aturan(id_aturan):
    angka = re.sub(r"\D", "", id_aturan)
    return int(angka) if angka else 0


# Kandidat Aturan
def pilih_aturan_kandidat(pertanyaan, chunk_terambil, semua_aturan):
    id_kandidat = set()
    for chunk in chunk_terambil:
        for id_aturan in chunk.get("aturan") or []:
            id_kandidat.add(id_aturan)
    for nomor in POLA_SEBUT_ATURAN.findall(pertanyaan):
        id_kandidat.add(f"R{int(nomor)}")

    kandidat = [semua_aturan[i] for i in id_kandidat if i in semua_aturan]
    if not kandidat:
        kandidat = list(semua_aturan.values())
    return sorted(kandidat, key=lambda aturan: nomor_aturan(aturan["id"]))


# Penyusunan Pesan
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


# Pesan Untuk Retry
def buat_pesan_ulang(pesan_pengguna, alasan):
    return (
        f"{pesan_pengguna}\n\n"
        f"Jawaban sebelumnya ditolak karena {alasan}. "
        "Ulangi jawabanmu dan keluarkan HANYA objek JSON sesuai format. "
        "Setiap langkah penalaran wajib memiliki kutipan dari chunk dan sitasi dari ID chunk yang boleh disitasi."
    )
