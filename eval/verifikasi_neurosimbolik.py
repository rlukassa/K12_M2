import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config
import verifikasi_prolog


def main():
    parser = argparse.ArgumentParser(description="Evaluasi verifikasi neuro-simbolik atas hasil_evaluasi.json")
    parser.add_argument("--tanpa-llm-hakim", action="store_true")
    args = parser.parse_args()

    if not config.PATH_HASIL.exists():
        print(f"[GAGAL] {config.PATH_HASIL} belum ada.", file=sys.stderr)
        sys.exit(1)

    with open(config.PATH_HASIL, encoding="utf-8") as f:
        hasil_evaluasi = json.load(f)

    # jalankan verifikasi prolog untuk seluruh pertanyaan yang terpetakan
    laporan = []
    total_terpetakan = 0
    total_bertentangan = 0
    total_konsisten = 0

    for item in hasil_evaluasi:
        verifikasi = verifikasi_prolog.verifikasi_jawaban_rag(
            item["pertanyaan"],
            item["rag"],
            id_pertanyaan=item["id"],
            pakai_llm=not args.tanpa_llm_hakim,
        )
        if not verifikasi["terverifikasi"]:
            continue

        total_terpetakan += 1
        if verifikasi["bertentangan"]:
            total_bertentangan += 1
        else:
            total_konsisten += 1

        laporan.append(
            {
                "id": item["id"],
                "jenis": item["jenis"],
                "pertanyaan": item["pertanyaan"],
                "jawaban_rag": item["rag"]["jawaban"],
                "benar_rag": item.get("benar_rag"),
                "status_verifikasi": verifikasi["status"],
                "bertentangan": verifikasi["bertentangan"],
                "alasan": verifikasi["alasan"],
                "konflik_pola": verifikasi.get("konflik_pola", []),
                "konflik_llm": verifikasi.get("konflik_llm"),
                "hasil_prolog": verifikasi["hasil_prolog"],
            }
        )
        print(f"[{item['id']}] {verifikasi['status']} (benar_rag={item.get('benar_rag')})", file=sys.stderr)

    # simpan hasil verifikasi neuro-simbolik
    with open(verifikasi_prolog.PATH_HASIL_NEUROSIMBOLIK, "w", encoding="utf-8") as f:
        json.dump(laporan, f, ensure_ascii=False, indent=2)

    print(
        f"\nRingkasan: {total_terpetakan} terpetakan | "
        f"{total_konsisten} konsisten | {total_bertentangan} bertentangan",
        file=sys.stderr,
    )
    print(f"Tersimpan di {verifikasi_prolog.PATH_HASIL_NEUROSIMBOLIK}", file=sys.stderr)


if __name__ == "__main__":
    main()
