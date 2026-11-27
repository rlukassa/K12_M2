import re
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

import config
import embedding_cache
import llm

POLA_ATURAN = re.compile(r"\b[Rr](\d+)\b")


# ekstrak kata-kata penting dari kueri
def _ekstrak_kata_kunci(teks):
    kata = re.findall(r"[a-zA-Z0-9]+", teks.lower())
    stop_words = {"yang", "dan", "di", "ke", "dari", "ini", "itu", "untuk", "pada", "adalah", "apakah"}
    return {k for k in kata if len(k) > 2 and k not in stop_words}


# hitung bonus leksikal kata kunci dan id aturan
def _hitung_bonus_leksikal(pertanyaan, chunk):
    bonus = 0.0
    teks_tanya = pertanyaan.lower()
    teks_chunk = chunk["teks"].lower()

    # periksa kecocokan nomor aturan
    aturan_tanya = {f"R{int(x)}" for x in POLA_ATURAN.findall(pertanyaan)}
    aturan_chunk = set(chunk.get("aturan", []))
    if aturan_tanya & aturan_chunk:
        bonus += 0.40

    # periksa kecocokan kata kunci domain
    kata_tanya = _ekstrak_kata_kunci(pertanyaan)
    if kata_tanya:
        kata_chunk = _ekstrak_kata_kunci(chunk["teks"])
        rasio_cocok = len(kata_tanya & kata_chunk) / len(kata_tanya)
        bonus += 0.25 * rasio_cocok

    # periksa indikasi aturan twist atau house rule
    if any(k in teks_tanya for k in ["house rule", "twist", "keyakinan", "conviction", "tumpukan besar"]):
        if chunk["sumber"] == "S2":
            bonus += 0.30

    return bonus


def ambil_chunk(pertanyaan, chunks, k=config.JUMLAH_CHUNK):
    if not chunks:
        return []

    # muat vektor chunk dari cache
    vektor_peta, tipe = embedding_cache.muat_atau_bangun_cache(chunks)
    vektor_kueri = embedding_cache.embed_kueri(pertanyaan)

    # bentuk matriks vektor chunk yang diizinkan
    list_vektor = []
    chunk_valid = []
    for c in chunks:
        cid = c["id"]
        if cid in vektor_peta:
            list_vektor.append(vektor_peta[cid])
            chunk_valid.append(c)

    if not chunk_valid:
        return chunks[:k]

    # pastikan vektor pertanyaan dan vektor chunk memakai model yang sama
    matriks_chunk = np.array(list_vektor)
    if matriks_chunk.shape[1] != vektor_kueri.shape[0]:
        raise llm.OllamaError(
            f"Ukuran vektor pertanyaan ({vektor_kueri.shape[0]}) tidak sama dengan "
            f"ukuran vektor chunk ({matriks_chunk.shape[1]}). "
            f"Cache embedding di {embedding_cache.DIR_EMBEDDING} kemungkinan lama. "
            "Hapus folder itu lalu jalankan ulang."
        )

    # hitung kemiripan kosinus
    vektor_kueri_2d = vektor_kueri.reshape(1, -1)
    sim_scores = cosine_similarity(vektor_kueri_2d, matriks_chunk)[0]

    # gabungkan skor embedding dan leksikal
    hasil_skor = []
    for i, c in enumerate(chunk_valid):
        skor_kos = float(sim_scores[i])
        skor_bonus = _hitung_bonus_leksikal(pertanyaan, c)
        skor_total = skor_kos + skor_bonus
        c_copy = dict(c)
        c_copy["skor"] = round(skor_total, 4)
        hasil_skor.append((skor_total, c_copy))

    # urutkan dari skor tertinggi
    hasil_skor.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in hasil_skor[:k]]
