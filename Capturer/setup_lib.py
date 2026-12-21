"""
One-time setup: downloads the OCR engine files into ./lib so the app
can run with no internet. Run this on any computer WITH internet:

    python setup_lib.py

Needs only Python 3 (no extra packages). Total download is about 15 MB.
"""
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "lib")
CDN = "https://cdn.jsdelivr.net/npm"

# (saved name, [candidate URLs tried in order])
FILES = [
    ("tesseract.min.js", [f"{CDN}/tesseract.js@5.1.1/dist/tesseract.min.js"]),
    ("worker.min.js", [f"{CDN}/tesseract.js@5.1.1/dist/worker.min.js"]),
] + [
    (n, [f"{CDN}/tesseract.js-core@{v}/{n}" for v in ("5.1.1", "5.1.0")])
    for n in (
        "tesseract-core.wasm.js",
        "tesseract-core-simd.wasm.js",
        "tesseract-core-lstm.wasm.js",
        "tesseract-core-simd-lstm.wasm.js",
    )
] + [
    ("eng.traineddata.gz", [f"{CDN}/@tesseract.js-data/eng@1.0.0/4.0.0_best_int/eng.traineddata.gz"]),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main():
    os.makedirs(LIB, exist_ok=True)
    failed = []
    for name, urls in FILES:
        dest = os.path.join(LIB, name)
        if os.path.exists(dest) and os.path.getsize(dest) > 1000:
            print(f"  have   {name}")
            continue
        for url in urls:
            try:
                data = fetch(url)
                if len(data) < 1000:
                    raise ValueError("file too small")
                with open(dest, "wb") as f:
                    f.write(data)
                print(f"  got    {name}  ({len(data) / 1e6:.1f} MB)")
                break
            except Exception as e:  # noqa: BLE001
                last = f"{url} -> {e}"
        else:
            print(f"  FAILED {name}  ({last})")
            failed.append(name)
    if failed:
        print("\nSome files failed. Check your internet connection and run again.")
        sys.exit(1)
    print("\nDone. Now upload this whole folder to your static host (see instructions).")


if __name__ == "__main__":
    main()
