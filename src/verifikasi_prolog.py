import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import config
import llm

PATH_KB_PROLOG = config.ROOT / "data" / "prolog" / "kb.pl"
PATH_PETA_PROLOG = config.ROOT / "data" / "prolog" / "peta_pertanyaan.json"
PATH_HASIL_NEUROSIMBOLIK = config.ROOT / "eval" / "hasil_neurosimbolik.json"

SISTEM_HAKIM_PROLOG = """Kamu adalah pemeriksa konsistensi logika neuro-simbolik.
Bandingkan JAWABAN RAG dengan hasil kebenaran simbolik PROLOG M1.
Jika JAWABAN RAG menyatakan fakta atau kesimpulan yang bertentangan dengan hasil PROLOG, isi "bertentangan" dengan true.
Jika JAWABAN RAG sejalan dan tidak menyangkal hasil PROLOG, isi "bertentangan" dengan false.
Nilai hitungan sementara pada langkah penalaran (sebelum aturan batas bawah diterapkan) tidak dianggap bertentangan jika kesimpulan akhirnya sesuai.

Keluarkan HANYA satu objek JSON dengan format berikut:
{
  "bertentangan": false,
  "kueri_konflik": [],
  "alasan": "singkat dalam bahasa Indonesia"
}"""


# cari lokasi executable swi-prolog
def cari_swipl():
    dari_env = os.environ.get("SWIPL_PATH")
    if dari_env and Path(dari_env).exists():
        return dari_env
    dari_path = shutil.which("swipl")
    if dari_path:
        return dari_path
    home = Path.home()
    kandidat = [
        Path("C:/Program Files/swipl/bin/swipl.exe"),
        Path("C:/Program Files (x86)/swipl/bin/swipl.exe"),
        Path("C:/swipl/bin/swipl.exe"),
        home / "AppData" / "Local" / "Programs" / "swipl" / "bin" / "swipl.exe",
        home / "scoop" / "apps" / "swipl" / "current" / "bin" / "swipl.exe",
    ]
    for path in kandidat:
        if path.exists():
            return str(path)
    raise FileNotFoundError("SWI-Prolog (swipl) tidak ditemukan di PATH maupun Program Files.")


# ubah string fakta ke format atom atau angka prolog
def _format_term_prolog(nilai):
    teks = str(nilai).strip()
    if re.fullmatch(r"-?\d+", teks):
        return teks
    if re.fullmatch(r"[a-z][a-z0-9_]*", teks):
        return teks
    aman = teks.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{aman}'"


# jalankan skenario fakta dan daftar kueri classify/2 di swi-prolog
def jalankan_prolog(fakta, kueri_list, path_kb=PATH_KB_PROLOG):
    if not path_kb.exists():
        raise FileNotFoundError(f"Basis pengetahuan Prolog tidak ditemukan di {path_kb}")

    swipl = cari_swipl()
    baris = [
        ":- use_module(library(solution_sequences)).",
        ":- use_module(library(aggregate)).",
        f":- consult('{path_kb.resolve().as_posix()}').",
        "",
        "cek_kueri(I, K) :-",
        "    catch(",
        "        (   classify(I, K)",
        "        ->  format('HASIL|~w|~w|true|', [I, K]),",
        "            ( explain(classify(I, K), B) -> write_canonical(B) ; write('ok') ),",
        "            nl",
        "        ;   format('HASIL|~w|~w|false|', [I, K]),",
        "            ( why_not(classify(I, K), A) -> write_canonical(A) ; write('[]') ),",
        "            nl",
        "        ),",
        "        E,",
        "        format('HASIL|~w|~w|error|~w~n', [I, K, E])",
        "    ).",
        "",
        "jalankan_verifikasi :-",
        "    retractall(triple(_, _, _)),",
    ]

    # tambahkan seluruh triple fakta skenario
    for s, p, o in fakta:
        baris.append(
            f"    assertz(triple({_format_term_prolog(s)}, {_format_term_prolog(p)}, {_format_term_prolog(o)})),"
        )

    # tambahkan pemanggilan setiap kueri classify/2
    for item in kueri_list:
        ind = _format_term_prolog(item["individu"])
        kls = _format_term_prolog(item["kelas"])
        baris.append(f"    cek_kueri({ind}, {kls}),")
    baris.append("    true.")

    # tulis skrip sementara lalu eksekusi lewat swipl
    path_temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".pl", encoding="utf-8", delete=False) as tf:
            tf.write("\n".join(baris) + "\n")
            path_temp = Path(tf.name)

        proc = subprocess.run(
            [swipl, "-q", "-s", str(path_temp), "-g", "jalankan_verifikasi", "-t", "halt"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
    finally:
        if path_temp and path_temp.exists():
            path_temp.unlink(missing_ok=True)

    if proc.returncode != 0:
        raise RuntimeError(f"SWI-Prolog gagal (kode {proc.returncode}): {proc.stderr.strip()}")

    # parsing output baris HASIL dari swipl
    peta_kueri = {(k["individu"], k["kelas"]): k for k in kueri_list}
    hasil = []
    for line in proc.stdout.splitlines():
        if not line.startswith("HASIL|"):
            continue
        bagian = line.split("|", 4)
        if len(bagian) < 5:
            continue
        _, ind, kls, status, bukti = bagian
        info = peta_kueri.get((ind, kls), {})
        nilai_bool = status == "true" if status in ("true", "false") else None
        hasil.append(
            {
                "individu": ind,
                "kelas": kls,
                "hasil_prolog": nilai_bool,
                "harapan": info.get("harapan"),
                "makna": info.get("makna", ""),
                "bukti_prolog": bukti.strip(),
            }
        )
    return hasil


# muat file pemetaan pertanyaan ke kueri prolog
def muat_peta_pertanyaan(path=PATH_PETA_PROLOG):
    if not path.exists():
        raise FileNotFoundError(f"Peta pertanyaan Prolog belum ada di {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# normalisasi teks pertanyaan untuk pencocokan
def _normalisasi(teks):
    return re.sub(r"\s+", " ", str(teks).strip().lower())


# cari skenario prolog yang sesuai dengan pertanyaan
def cocokkan_pertanyaan(pertanyaan, peta, id_pertanyaan=None):
    # cocokkan berdasarkan id pertanyaan bila tersedia
    if id_pertanyaan:
        for item in peta:
            if item.get("id_pertanyaan") == id_pertanyaan:
                return item
            for p in item.get("terkait_parafrase", []):
                if p.get("id") == id_pertanyaan:
                    return item

    # cocokkan berdasarkan teks pertanyaan persis
    tanya_norm = _normalisasi(pertanyaan)
    for item in peta:
        if _normalisasi(item.get("pertanyaan", "")) == tanya_norm:
            return item
        for p in item.get("terkait_parafrase", []):
            if _normalisasi(p.get("pertanyaan", "")) == tanya_norm:
                return item

    # cocokkan berdasarkan kemiripan token jaccard >= 0.75
    token_tanya = set(re.findall(r"[a-z0-9]+", tanya_norm))
    terbaik = None
    skor_terbaik = 0.0
    for item in peta:
        kandidat_teks = [item.get("pertanyaan", "")] + [
            p.get("pertanyaan", "") for p in item.get("terkait_parafrase", [])
        ]
        for kt in kandidat_teks:
            token_k = set(re.findall(r"[a-z0-9]+", _normalisasi(kt)))
            if not token_tanya or not token_k:
                continue
            skor = len(token_tanya & token_k) / len(token_tanya | token_k)
            if skor > skor_terbaik:
                skor_terbaik = skor
                terbaik = item
    return terbaik if skor_terbaik >= 0.75 else None


# periksa kontradiksi pola teks deterministik terhadap kueri prolog
def _cek_pola_kontradiksi(keluaran_rag, skenario, hasil_prolog):
    gabungan = [keluaran_rag.get("jawaban", "")]
    for langkah in keluaran_rag.get("langkah_penalaran") or []:
        if isinstance(langkah, dict) and langkah.get("klaim"):
            gabungan.append(langkah["klaim"])
    teks_rag = " ".join(gabungan).lower()

    konflik = []
    peta_hasil = {(h["individu"], h["kelas"]): h["hasil_prolog"] for h in hasil_prolog}
    for item in skenario.get("kueri", []):
        ind = item["individu"]
        kls = item["kelas"]
        if peta_hasil.get((ind, kls)) is None:
            continue
        for pola in item.get("larangan_teks", []):
            if re.search(pola, teks_rag):
                konflik.append(
                    {
                        "kueri": f"classify({ind}, {kls})",
                        "hasil_prolog": peta_hasil[(ind, kls)],
                        "makna": item.get("makna", ""),
                        "pola_terdeteksi": pola,
                    }
                )
                break
    return konflik


# periksa konsistensi semantik jawaban rag terhadap prolog memakai qwen
def _cek_konflik_llm(pertanyaan, keluaran_rag, hasil_prolog):
    daftar_fakta_prolog = "\n".join(
        f"- classify({h['individu']}, {h['kelas']}) = {h['hasil_prolog']} -> {h['makna']}"
        for h in hasil_prolog
    )
    daftar_klaim = "\n".join(
        f"- {l.get('klaim', '')}"
        for l in (keluaran_rag.get("langkah_penalaran") or [])
        if isinstance(l, dict)
    )
    pesan = (
        f"PERTANYAAN:\n{pertanyaan}\n\n"
        f"HASIL PROLOG M1:\n{daftar_fakta_prolog}\n\n"
        f"JAWABAN RAG:\n{keluaran_rag.get('jawaban', '')}\n\n"
        f"LANGKAH PENALARAN RAG:\n{daftar_klaim or '(kosong)'}"
    )
    respons = llm.chat(SISTEM_HAKIM_PROLOG, pesan, format_json=True)
    awal = respons.find("{")
    akhir = respons.rfind("}")
    if awal == -1 or akhir <= awal:
        return None
    try:
        data = json.loads(respons[awal : akhir + 1])
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    return {
        "bertentangan": bool(data.get("bertentangan")),
        "kueri_konflik": data.get("kueri_konflik") or [],
        "alasan": str(data.get("alasan") or "").strip(),
    }


# verifikasi jawaban sistem rag menggunakan basis pengetahuan prolog m1
def verifikasi_jawaban_rag(pertanyaan, keluaran_rag, id_pertanyaan=None, pakai_llm=True):
    peta = muat_peta_pertanyaan()
    skenario = cocokkan_pertanyaan(pertanyaan, peta, id_pertanyaan=id_pertanyaan)
    if skenario is None:
        return {
            "terverifikasi": False,
            "status": "tidak_terpetakan",
            "bertentangan": False,
            "alasan": "Pertanyaan belum memiliki padanan skenario klasifikasi Prolog M1.",
            "hasil_prolog": [],
        }

    hasil_prolog = jalankan_prolog(skenario["fakta"], skenario["kueri"])

    # tandai bertentangan jika rag abstain pada pertanyaan yang terjawab prolog
    if keluaran_rag.get("abstain"):
        return {
            "terverifikasi": True,
            "id_cq": skenario["id_cq"],
            "status": "bertentangan",
            "bertentangan": True,
            "alasan": "RAG abstain padahal basis pengetahuan Prolog M1 dapat mengklasifikasikan skenario.",
            "konflik_pola": [],
            "konflik_llm": None,
            "hasil_prolog": hasil_prolog,
        }

    # gabungkan pemeriksaan pola deterministik dan hakim llm
    konflik_pola = _cek_pola_kontradiksi(keluaran_rag, skenario, hasil_prolog)
    konflik_llm = None
    peringatan_llm = None
    if pakai_llm:
        try:
            konflik_llm = _cek_konflik_llm(pertanyaan, keluaran_rag, hasil_prolog)
        except llm.OllamaError as e:
            peringatan_llm = str(e)

    bertentangan = bool(konflik_pola or (konflik_llm and konflik_llm.get("bertentangan")))
    alasan_bagian = []
    if konflik_pola:
        alasan_bagian.append(
            "Pola kontradiksi terdeteksi pada: "
            + ", ".join(k["kueri"] for k in konflik_pola)
        )
    if konflik_llm and konflik_llm.get("bertentangan") and konflik_llm.get("alasan"):
        alasan_bagian.append(konflik_llm["alasan"])
    if not alasan_bagian:
        alasan_bagian.append(
            (konflik_llm or {}).get("alasan")
            or "Jawaban RAG konsisten dengan seluruh hasil klasifikasi Prolog M1."
        )

    hasil = {
        "terverifikasi": True,
        "id_cq": skenario["id_cq"],
        "status": "bertentangan" if bertentangan else "konsisten",
        "bertentangan": bertentangan,
        "alasan": " | ".join(alasan_bagian),
        "konflik_pola": konflik_pola,
        "konflik_llm": konflik_llm,
        "hasil_prolog": hasil_prolog,
    }
    if peringatan_llm:
        hasil["peringatan_llm"] = peringatan_llm
    return hasil


def main():
    parser = argparse.ArgumentParser(description="Verifikasi neuro-simbolik jawaban RAG dengan Prolog M1")
    parser.add_argument("pertanyaan")
    parser.add_argument("--id-pertanyaan", default=None)
    parser.add_argument("--tanpa-llm-hakim", action="store_true")
    args = parser.parse_args()

    from ask import jalankan

    try:
        keluaran, peringatan = jalankan(args.pertanyaan)
        verifikasi = verifikasi_jawaban_rag(
            args.pertanyaan,
            keluaran,
            id_pertanyaan=args.id_pertanyaan,
            pakai_llm=not args.tanpa_llm_hakim,
        )
    except (llm.OllamaError, FileNotFoundError, RuntimeError, ValueError) as e:
        print(f"[GAGAL] {e}", file=sys.stderr)
        sys.exit(1)

    keluaran["verifikasi_prolog"] = verifikasi
    print(json.dumps(keluaran, ensure_ascii=False, indent=2))
    for p in peringatan:
        print(f"[PERINGATAN] {p}", file=sys.stderr)
    if verifikasi.get("bertentangan"):
        print(f"[BERTENTANGAN DENGAN PROLOG] {verifikasi['alasan']}", file=sys.stderr)


if __name__ == "__main__":
    main()
