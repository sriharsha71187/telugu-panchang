"""Tell IndexNow search engines (Bing, Yandex, Seznam, Naver; Bing results
also power DuckDuckGo and Yahoo) which pages changed. Run after a deploy:  python tools/indexnow.py https://nripanchang.com

Reads the live sitemap and submits all of its URLs (IndexNow accepts up to 10,000 per request).
Daily panchang pages change every day, so a full resubmission on each deploy is accurate.
The key is the public INDEXNOW_KEY from build.py, served at /{key}.txt.
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

# Read the key from build.py without importing it (keeps this job free of the build's dependencies)
INDEXNOW_KEY = re.search(r'INDEXNOW_KEY", "([0-9a-f]+)"',
                         (Path(__file__).resolve().parent.parent / "build.py").read_text()).group(1)


def get(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "nripanchang-indexnow"}), timeout=30) as r:
        return r.read().decode("utf-8")


def main() -> int:
    origin = sys.argv[1].rstrip("/")
    host = origin.split("://", 1)[1].split("/", 1)[0]
    key_url = f"{origin}/{INDEXNOW_KEY}.txt"
    for _ in range(10):  # Pages can take a minute to serve the new deploy
        try:
            if get(key_url).strip() == INDEXNOW_KEY:
                break
        except Exception:
            pass
        time.sleep(30)
    else:
        print(f"key file not live at {key_url}; skipping")
        return 0
    urls = re.findall(r"<loc>([^<]+)</loc>", get(f"{origin}/sitemap.xml"))[:10000]
    body = json.dumps({"host": host, "key": INDEXNOW_KEY, "keyLocation": key_url, "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: submitted {len(urls)} URLs, HTTP {r.status}")
    except urllib.error.HTTPError as e:
        print(f"IndexNow: HTTP {e.code} {e.read()[:200]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
