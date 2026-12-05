import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import config
import korpus
from ask import jalankan
from llm import OllamaError

PATH_HALAMAN = config.ROOT / "src" / "antarmuka.html"
PATH_ATURAN = config.ROOT / "data" / "aturan.json"


def muat_aturan():
    with open(PATH_ATURAN, encoding="utf-8") as f:
        return {a["id"]: a["teks"] for a in json.load(f)}


CHUNKS = korpus.muat_chunk()
PETA_CHUNK = {c["id"]: c for c in CHUNKS}
ATURAN = muat_aturan()


def tanya(pertanyaan):
    keluaran, peringatan = jalankan(pertanyaan, chunks=CHUNKS)
    # sertakan isi chunk dan teks aturan supaya sitasi bisa dibuka di halaman
    chunk = {
        cid: {"judul": PETA_CHUNK[cid].get("judul", ""), "teks": PETA_CHUNK[cid]["teks"]}
        for cid in keluaran["chunk_terambil"]
    }
    aturan = {
        langkah["aturan"]: ATURAN.get(langkah["aturan"], "")
        for langkah in keluaran["langkah_penalaran"]
        if langkah.get("aturan")
    }
    return {"keluaran": keluaran, "peringatan": peringatan, "chunk": chunk, "aturan": aturan}


class Penangan(BaseHTTPRequestHandler):
    def kirim(self, kode, isi, tipe="application/json; charset=utf-8"):
        data = isi if isinstance(isi, bytes) else json.dumps(isi, ensure_ascii=False).encode("utf-8")
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.kirim(200, PATH_HALAMAN.read_bytes(), "text/html; charset=utf-8")
        else:
            self.kirim(404, {"galat": "Halaman tidak ditemukan"})

    def do_POST(self):
        if self.path != "/tanya":
            self.kirim(404, {"galat": "Halaman tidak ditemukan"})
            return
        try:
            panjang = int(self.headers.get("Content-Length", 0))
            pertanyaan = json.loads(self.rfile.read(panjang) or b"{}").get("pertanyaan", "").strip()
        except (ValueError, json.JSONDecodeError):
            self.kirim(400, {"galat": "Permintaan tidak valid"})
            return
        if not pertanyaan:
            self.kirim(400, {"galat": "Pertanyaan kosong"})
            return
        try:
            self.kirim(200, tanya(pertanyaan))
        except (OllamaError, ValueError, RuntimeError) as e:
            self.kirim(500, {"galat": str(e)})

    def log_message(self, format, *args):
        print(f"{self.address_string()} {format % args}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Antarmuka percakapan sistem RAG")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Penangan)
    print(f"Buka http://localhost:{args.port} di browser. Tekan Ctrl+C untuk berhenti.", file=sys.stderr)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
