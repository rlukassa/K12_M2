import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

import config
import llm

DIR_EMBEDDING = config.ROOT / "data" / "embeddings"
PATH_CACHE_NPY = DIR_EMBEDDING / "cache_embedding.npy"
PATH_CACHE_META = DIR_EMBEDDING / "cache_meta.json"


# hitung md5 dari teks seluruh chunk
def _hitung_hash_chunks(chunks):
    konten = "".join(f"{c['id']}:{c['teks']}" for c in chunks)
    return hashlib.md5(konten.encode("utf-8")).hexdigest()


# bangun embedding dengan ollama atau fallback tfidf
def _buat_vektor(daftar_teks):
    try:
        vektor = llm.embed(daftar_teks)
        return np.array(vektor, dtype=np.float32), "ollama"
    except Exception:
        vectorizer = TfidfVectorizer()
        matriks = vectorizer.fit_transform(daftar_teks).toarray()
        return matriks.astype(np.float32), "tfidf"


# muat cache atau bangun baru jika tidak valid
def muat_atau_bangun_cache(chunks):
    DIR_EMBEDDING.mkdir(parents=True, exist_ok=True)
    hash_sekarang = _hitung_hash_chunks(chunks)

    # periksa keberadaan dan kecocokan cache
    if PATH_CACHE_NPY.exists() and PATH_CACHE_META.exists():
        try:
            with open(PATH_CACHE_META, encoding="utf-8") as f:
                meta = json.load(f)
            if meta.get("hash_chunks") == hash_sekarang and len(meta.get("chunk_ids", [])) == len(chunks):
                vektor_matriks = np.load(PATH_CACHE_NPY)
                return {c["id"]: vektor_matriks[i] for i, c in enumerate(chunks)}, meta.get("tipe", "ollama")
        except Exception:
            pass

    # bangun vektor baru untuk seluruh chunk
    daftar_teks = [c["teks"] for c in chunks]
    vektor_matriks, tipe = _buat_vektor(daftar_teks)

    # simpan ke cache
    np.save(PATH_CACHE_NPY, vektor_matriks)
    meta = {
        "hash_chunks": hash_sekarang,
        "chunk_ids": [c["id"] for c in chunks],
        "tipe": tipe,
        "model": config.MODEL_EMBEDDING,
    }
    with open(PATH_CACHE_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return {c["id"]: vektor_matriks[i] for i, c in enumerate(chunks)}, tipe


# embed pertanyaan tunggal
def embed_kueri(teks, tipe="ollama", chunks=None):
    if tipe == "ollama":
        try:
            vektor = llm.embed([teks])[0]
            return np.array(vektor, dtype=np.float32)
        except Exception:
            pass

    # fallback menggunakan tfidf
    if chunks:
        corpus = [c["teks"] for c in chunks] + [teks]
        vectorizer = TfidfVectorizer()
        matriks = vectorizer.fit_transform(corpus).toarray()
        return matriks[-1].astype(np.float32)
    return np.zeros(128, dtype=np.float32)
