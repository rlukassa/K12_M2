import config
import llm
import retrieval


# delegasikan pemilihan chunk ke modul retrieval
def ambil_chunk(pertanyaan, chunks, k=config.JUMLAH_CHUNK):
    return retrieval.ambil_chunk(pertanyaan, chunks, k=k)


# delegasikan pembuatan jawaban ke modul generasi
def buat_jawaban(pertanyaan, chunk_terambil):
    try:
        import generasi

        return generasi.buat_jawaban(pertanyaan, chunk_terambil)
    except (ImportError, AttributeError):
        raise NotImplementedError("Modul generasi belum diimplementasikan oleh Nazih")


# jawab kueri langsung tanpa konteks retrieval
def jawab_tanpa_retrieval(pertanyaan):
    return llm.chat(
        "Jawab pertanyaan berikut dengan singkat dan jelas dalam bahasa Indonesia.",
        pertanyaan,
    )
