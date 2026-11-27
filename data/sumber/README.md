# Sumber Korpus Milestone 2

Folder ini berisi dokumen sumber yang menjadi dasar `data/chunks.jsonl`.
Dokumen diturunkan dari hasil Milestone 1 kelompok 12 (Camel Up edisi ke-2).
Laporan M1 yang asli ada di `doc/m1/`:

| File | Isi |
| --- | --- |
| `doc/m1/part1_daftar_aturan_dan_ontologi.pdf` | Laporan M1 Part 1: Deskripsi Domain, Ontologi, Lampiran A (Tabel Aturan Final dan Competency Question) |
| `doc/m1/part2_basis_pengetahuan_dan_explanation.pdf` | Laporan M1 Part 2: Pemetaan ontologi ke Prolog, basis pengetahuan, Explanation |

## Isi folder ini

| File | Sumber M1 | Peran |
| --- | --- | --- |
| `S1_aturan_camel_up.md` | `S1_rulebook_camel_up_2nd_edition.pdf` (rulebook resmi edisi ke-2) | Aturan dasar permainan, R1 sampai R32 |
| `S2_house_rules.md` | `S2_house_rules_kelompok.pdf` (kumpulan house rule buatan kelompok) | Tiga house rule, R33 sampai R35 |

Daftar aturan yang otoritatif ada di `data/aturan.json` (35 aturan, kolom
`id`, `teks`, `jenis`, `sumber`). Folder ini tidak boleh berisi berkas lain
yang tidak diawali `S<angka>` karena `src/korpus.py` hanya memproses berkas
dengan pola itu.

## Penyimpangan terhadap dokumen sumber M1

Dokumen sumber asli M1 adalah dua PDF: buku aturan resmi Camel Up edisi
ke-2 dan kumpulan house rule kelompok. Yang dipakai sebagai korpus RAG di
repo ini adalah dua berkas markdown di atas, yaitu distillasi dari kedua PDF
itu ke bahasa Indonesia dengan label aturan `(R1)` sampai `(R35)` ditulis
eksplisit di dalam teks.

Penyimpangan ini disengaja. Alasannya:

1. **Batas pemotongan chunk.** `src/korpus.py` memotong PDF per halaman.
   Aturan yang panjang terpotong antar halaman, sehingga satu chunk bisa
   memuat setengah aturan dan aturan jadi tidak terambil utuh. Markdown
   dengan heading per bagian aturan membuat batas potong jatuh tepat di
   antara aturan.
2. **Keterlacakan aturan.** Chunk harus bisa mengaitkan ID aturan. Label
   `(R1)` sampai `(R35)` memungkinkan ID aturan diambil langsung dari teks
   chunk secara deterministik, bukan dari pencocokan kalimat yang rapuh.
3. **Hak cipta.** Rulebook resmi Camel Up edisi ke-2 (Bogen, 2018) adalah
   dokumen commercial dan tidak ikut dibagikan di repositori kelompok.

Yang **tidak** berubah: isi kedua berkas markdown sudah dicocokkan dengan
Tabel Aturan Final pada Lampiran A.1 Laporan M1 Part 1. Seluruh 35 aturan
pada `data/aturan.json` berasal dari tabel tersebut, dan `data/aturan.json`
adalah daftar yang dipakai bersama oleh semua anggota.

## Yang harus dicatat di laporan

Bagian ini wajib masuk ke `doc/laporan.md` (pemilik: Aliya) sebagai bagian
"metode pembentukan korpus", karena SPEC Milestone 2 meminta korpus, daftar
aturan, dan dokumen sumber sama dengan Milestone 1:

- dokumen sumber M1 adalah dua PDF, sedangkan korpus memakai distillasi
  markdown-nya;
- alasan distillasi seperti tiga poin di atas;
- konfirmasi bahwa isi distillasi sudah diverifikasi cocok dengan Tabel
  Aturan Final M1.

Kalau dokumen sumber PDF asli berhasil diperoleh dan boleh dibagikan,
`_baca_pdf` di `src/korpus.py` sudah siap membacanya. Ganti saja kedua
berkas markdown dengan PDF-nya dan jalankan `python src/korpus.py`; ID chunk
akan berubah karena pemotongan per halaman berbeda, jadi `data/chunks.jsonl`
harus dibangun ulang dan chunk yang dirujuk di `eval/pertanyaan.json`
ikut diperbarui.
