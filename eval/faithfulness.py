import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config
import korpus
from ask import jalankan

PATH_FAITHFULNESS = config.ROOT / "eval" / "hasil_faithfulness.json"


def main():
    with open(config.PATH_HASIL, encoding="utf-8") as f:
        hasil_evaluasi = json.load(f)
    lama = {}
    if PATH_FAITHFULNESS.exists():
        with open(PATH_FAITHFULNESS, encoding="utf-8") as f:
            lama = {h["id"]: h for h in json.load(f)}

    chunks = korpus.muat_chunk()
    hasil = []
    for h in hasil_evaluasi:
        rag = h["rag"]
        if h.get("benar_rag") is not True or rag["abstain"] or not rag["sitasi"]:
            continue
        print(f"Menjalankan {h['id']}", file=sys.stderr)
        baru, _ = jalankan(h["pertanyaan"], kecualikan=rag["sitasi"], chunks=chunks)
        hasil.append({
            "id": h["id"],
            "pertanyaan": h["pertanyaan"],
            "jawaban_benar": h["jawaban_benar"],
            "jawaban_awal": rag["jawaban"],
            "dikecualikan": rag["sitasi"],
            "jawaban_baru": baru["jawaban"],
            "abstain_baru": baru["abstain"],
            # abstain pasti tidak tetap_benar, jawaban lain dinilai manual
            "tetap_benar": False if baru["abstain"] else lama.get(h["id"], {}).get("tetap_benar"),
        })

    with open(PATH_FAITHFULNESS, "w", encoding="utf-8") as f:
        json.dump(hasil, f, ensure_ascii=False, indent=2)
    print(f"{len(hasil)} jawaban diuji. Isi kolom tetap_benar di {PATH_FAITHFULNESS} secara manual.", file=sys.stderr)


if __name__ == "__main__":
    main()
