"""Download four CC BY 4.0 paper PDFs on a machine that can reach publishers.

See README.md for citations, source versions, license conditions and exclusions.
Never run this script as part of a build or training pipeline.
"""
from pathlib import Path
import hashlib
import os
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
PAPERS = {
    "01-mia-arxiv-v2.pdf": "https://arxiv.org/pdf/2411.09813v2",
    "02-aljofey-electronics.pdf": "https://www.mdpi.com/2079-9292/9/9/1514/pdf",
    "03-rashid-computer-networks.pdf": "https://www.sciencedirect.com/science/article/pii/S1389128624002305/pdfft?pid=1-s2.0-S1389128624002305-main.pdf",
    "04-linh-hung-data-in-brief.pdf": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12552964/pdf/main.pdf",
}
MAX_BYTES = 40 * 1024 * 1024


def download(name, url):
    target = HERE / name
    if target.exists():
        print(f"SKIP {name}: file đã tồn tại, không ghi đè")
        return True
    tmp = None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; research-paper-download/1.0)"})
        with urllib.request.urlopen(req, timeout=45) as response, tempfile.NamedTemporaryFile(dir=HERE, prefix=".download-", delete=False) as out:
            tmp = Path(out.name)
            digest = hashlib.sha256()
            size = 0
            while True:
                block = response.read(65536)
                if not block:
                    break
                size += len(block)
                if size > MAX_BYTES:
                    raise ValueError("vượt giới hạn 40 MB")
                digest.update(block)
                out.write(block)
        with tmp.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                raise ValueError("không phải PDF (có thể là trang lỗi hoặc đăng nhập)")
            stream.seek(max(0, size - 2048))
            if b"%%EOF" not in stream.read():
                raise ValueError("PDF có vẻ không đầy đủ")
        # The temporary file is complete before an exclusive hard link makes it visible.
        os.link(tmp, target)
        print(f"OK {name} · {size} bytes · SHA-256 {digest.hexdigest()}")
        return True
    except (OSError, ValueError) as exc:
        print(f"LỖI {name}: {exc}")
        return False
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def main():
    results = [download(name, url) for name, url in PAPERS.items()]
    print("Hãy mở từng PDF kiểm tra đúng bài; kiểm tra PDF không xác minh nội dung hoặc quyền của ảnh bên thứ ba.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
