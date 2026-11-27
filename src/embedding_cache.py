import hashlib
import json

import numpy as np

import config
import llm

DIR_EMBEDDING = config.ROOT / "data" / "embeddings"
PATH_CACHE_NPY = DIR_EMBEDDING / "cache_embedding.npy"
PATH_CACHE_META = DIR_EMBEDDING / "cache_meta.json"

# satu-satunya metode embedding yang dipakai di semua eksperimen
TIPE_EMBEDDING = "ollama"

PESAN_OLLAMA_MATI = (
    f"Ollama belum jalan atau model embedding belum tersedia. "
    f"Pastikan Ollama hidup di {config.OLLAMA_URL} dan model '{config.MODEL_EMBEDDING}' sudah ada "
    f"(jalankan: ollama pull {config.MODEL_EMBEDDING}). "
    f"Program dihentikan di sini supaya konfigurasi eksperimen tetap sama untuk semua anggota."
)


# hitung md5 dari teks seluruh chunk
def _hitung_hash_chunks(chunks):
    konten = "".join(f"{c['id']}:{c['teks']}" for c in chunks)
    return hashlib.md5(konten.encode("utf-8")).hexdigest()


# bangun embedding lewat ollama; tidak ada cadangan supaya konfigurasi eksperimen seragam
def _buat_vektor(daftar_teks):
    try:
        vektor = llm.embed(daftar_teks)
    except Exception as e:
        raise llm.OllamaError(PESAN_OLLAMA_MATI) from e

    matriks = np.array(vektor, dtype=np.float32)
    if matriks.ndim != 2 or matriks.shape[0] != len(daftar_teks):
        raise llm.OllamaError(
            f"Ollama mengembalikan {matriks.shape} vektor untuk {len(daftar_teks)} teks. "
            f"Periksa apakah model '{config.MODEL_EMBEDDING}' sudah lengkap."
        )
    return matriks


# muat cache atau bangun baru jika tidak valid
def muat_atau_bangun_cache(chunks):
    DIR_EMBEDDING.mkdir(parents=True, exist_ok=True)
    hash_sekarang = _hitung_hash_chunks(chunks)

    # periksa keberadaan dan kecocokan cache
    if PATH_CACHE_NPY.exists() and PATH_CACHE_META.exists():
        try:
            with open(PATH_CACHE_META, encoding="utf-8") as f:
                meta = json.load(f)
            cache_cocok = (
                meta.get("hash_chunks") == hash_sekarang
                and meta.get("tipe") == TIPE_EMBEDDING
                and meta.get("model") == config.MODEL_EMBEDDING
                and len(meta.get("chunk_ids", [])) == len(chunks)
            )
            if cache_cocok:
                vektor_matriks = np.load(PATH_CACHE_NPY)
                if vektor_matriks.shape[0] == len(chunks):
                    return {c["id"]: vektor_matriks[i] for i, c in enumerate(chunks)}, TIPE_EMBEDDING
        except Exception:
            pass

    # bangun vektor baru untuk seluruh chunk
    daftar_teks = [c["teks"] for c in chunks]
    vektor_matriks = _buat_vektor(daftar_teks)

    # simpan ke cache
    np.save(PATH_CACHE_NPY, vektor_matriks)
    meta = {
        "hash_chunks": hash_sekarang,
        "chunk_ids": [c["id"] for c in chunks],
        "tipe": TIPE_EMBEDDING,
        "model": config.MODEL_EMBEDDING,
    }
    with open(PATH_CACHE_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return {c["id"]: vektor_matriks[i] for i, c in enumerate(chunks)}, TIPE_EMBEDDING


# embed pertanyaan tunggal dengan model yang sama dengan chunk
def embed_kueri(teks):
    try:
        vektor = llm.embed([teks])[0]
    except Exception as e:
        raise llm.OllamaError(PESAN_OLLAMA_MATI) from e
    return np.array(vektor, dtype=np.float32)
