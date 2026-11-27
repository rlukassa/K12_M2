import json
from pathlib import Path
import re
import sys

try:
    import pymupdf
except ImportError:  # pymupdf sebelum 1.24.3 hanya menyediakan nama "fitz"
    import fitz as pymupdf

import config

POLA_ID_CHUNK = re.compile(r"^S\d+_c\d+$")
POLA_ATURAN = re.compile(r"\b[Rr](\d+)\b")


# ekstrak id aturan yang disebut dalam teks
def _ekstrak_aturan(teks):
    temu = POLA_ATURAN.findall(teks)
    return sorted(list({f"R{int(x)}" for x in temu if 1 <= int(x) <= 35}))


# potong teks panjang dengan window dan overlap
def _potong_sliding_window(teks, ukuran_kata=250, overlap_kata=50):
    kata = teks.split()
    if len(kata) <= ukuran_kata:
        return [teks]
    chunks = []
    langkah = max(1, ukuran_kata - overlap_kata)
    for i in range(0, len(kata), langkah):
        potongan = " ".join(kata[i : i + ukuran_kata])
        chunks.append(potongan)
        if i + ukuran_kata >= len(kata):
            break
    return chunks


# ekstrak teks dari file markdown berdasarkan heading
def _baca_markdown(path):
    konten = path.read_text(encoding="utf-8")
    baris = konten.splitlines()
    bagian = []
    judul_sekarang = path.stem
    teks_sekarang = []
    for b in baris:
        if b.startswith("#"):
            if teks_sekarang:
                teks_gabung = "\n".join(teks_sekarang).strip()
                if teks_gabung:
                    bagian.append((judul_sekarang, teks_gabung))
            judul_sekarang = b.lstrip("#").strip()
            teks_sekarang = []
        else:
            teks_sekarang.append(b)
    if teks_sekarang:
        teks_gabung = "\n".join(teks_sekarang).strip()
        if teks_gabung:
            bagian.append((judul_sekarang, teks_gabung))
    return bagian


# ekstrak teks per halaman dari file pdf
def _baca_pdf(path):
    halaman_list = []
    with pymupdf.open(path) as doc:
        for idx, page in enumerate(doc):
            teks = page.get_text().strip()
            if len(teks) >= 60:
                halaman_list.append((f"{path.stem} hal {idx + 1}", teks))
    return halaman_list


def bangun_chunk(path_sumber):
    path_sumber = Path(path_sumber)
    berkas_list = sorted([f for f in path_sumber.iterdir() if f.is_file() and not f.name.startswith(".")])
    semua_chunk = []
    penghitung_sumber = {}

    # proses setiap file sumber secara berurutan
    for berkas in berkas_list:
        cocok_sumber = re.match(r"^(S\d+)", berkas.stem)
        if not cocok_sumber:
            continue
        sumber = cocok_sumber.group(1)
        if sumber not in penghitung_sumber:
            penghitung_sumber[sumber] = 0

        # baca file sesuai tipe format
        if berkas.suffix.lower() == ".md":
            item_teks = _baca_markdown(berkas)
        elif berkas.suffix.lower() == ".pdf":
            item_teks = _baca_pdf(berkas)
        else:
            item_teks = [(berkas.stem, berkas.read_text(encoding="utf-8", errors="ignore"))]

        # pecah konten menjadi unit chunk
        for judul, teks_isi in item_teks:
            daftar_potongan = _potong_sliding_window(teks_isi, ukuran_kata=220, overlap_kata=40)
            for pot in daftar_potongan:
                pot = pot.strip()
                if not pot:
                    continue
                penghitung_sumber[sumber] += 1
                id_chunk = f"{sumber}_c{penghitung_sumber[sumber]:02d}"
                aturan_disebut = _ekstrak_aturan(pot)
                semua_chunk.append(
                    {
                        "id": id_chunk,
                        "sumber": sumber,
                        "teks": pot,
                        "judul": judul,
                        "aturan": aturan_disebut,
                    }
                )

    return semua_chunk


def simpan_chunk(chunks, path=config.PATH_CHUNKS):
    validasi_chunk(chunks)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")


def muat_chunk(path=config.PATH_CHUNKS):
    if not path.exists():
        raise FileNotFoundError(f"{path} belum ada. Jalankan 'python src/korpus.py' terlebih dahulu.")
    with open(path, encoding="utf-8") as f:
        chunks = [json.loads(baris) for baris in f if baris.strip()]
    validasi_chunk(chunks)
    return chunks


def validasi_chunk(chunks):
    ids = set()
    for i, chunk in enumerate(chunks):
        for kolom in ("id", "sumber", "teks"):
            if kolom not in chunk:
                raise ValueError(f"Chunk ke-{i} tidak memiliki kolom '{kolom}'")
        if not POLA_ID_CHUNK.match(chunk["id"]):
            raise ValueError(f"ID chunk '{chunk['id']}' tidak sesuai format, contoh yang benar S1_c03")
        if not chunk["id"].startswith(chunk["sumber"] + "_"):
            raise ValueError(f"ID chunk '{chunk['id']}' tidak sesuai dengan sumber '{chunk['sumber']}'")
        if chunk["id"] in ids:
            raise ValueError(f"ID chunk '{chunk['id']}' muncul lebih dari sekali")
        ids.add(chunk["id"])


if __name__ == "__main__":
    chunks = bangun_chunk(config.PATH_SUMBER)
    simpan_chunk(chunks)
    print(f"{len(chunks)} chunk disimpan ke {config.PATH_CHUNKS}", file=sys.stderr)
