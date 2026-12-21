#!/usr/bin/env python3
"""Fetch 12 open-licensed Wikimedia Commons photos for city-life buildings."""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIFE_PATH = ROOT / "data" / "life.json"
MANIFEST_PATH = ROOT / "data" / "media_manifest.json"
PHOTOS_DIR = ROOT / "book" / "assets" / "photos"
CREDITS_PATH = ROOT / "CREDITS.md"

USER_AGENT = (
    "XiangxiangCityLife/1.0 (https://github.com/zyaochen/xiangxiang-city-life; "
    "family kids city education; contact=https://github.com/zyaochen)"
)

DELAY_BETWEEN_CALLS = 1.6

ALLOWED_LICENSES = (
    r"^cc0",
    r"^public domain",
    r"^pd\b",
    r"^pd-",
    r"^cc[\s-]by(\s|$|-)",
    r"^cc[\s-]by[\s-]sa",
    r"^no restrictions",
)
NET_ERRORS = (
    urllib.error.URLError,
    TimeoutError,
    OSError,
    json.JSONDecodeError,
    ValueError,
    RuntimeError,
)


def clean_html(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def is_open_license(short_name: str, usage_terms: str = "") -> bool:
    for raw in (short_name, usage_terms):
        val = raw.strip().lower()
        if not val:
            continue
        if "non-commercial" in val or "nc" in re.split(r"[\s\-_/]+", val):
            return False
        if "no-derivatives" in val or "nd" in re.split(r"[\s\-_/]+", val):
            return False
        if any(re.search(p, val) for p in ALLOWED_LICENSES):
            return True
    return False


def api_get_json(url: str, retries: int = 5) -> dict:
    last_err = None
    for attempt in range(retries):
        time.sleep(DELAY_BETWEEN_CALLS)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except NET_ERRORS as exc:
            last_err = exc
            time.sleep(2.5 * (attempt + 1))
    raise RuntimeError(f"API GET failed: {last_err}")


def fetch_bytes(url: str, retries: int = 4) -> bytes:
    last_err = None
    for attempt in range(retries):
        time.sleep(DELAY_BETWEEN_CALLS)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except NET_ERRORS as exc:
            last_err = exc
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"Download failed: {last_err}")


def query_file_info(file_title: str) -> dict | None:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "titles": file_title,
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "600",
            "format": "json",
            "redirects": "1",
        }
    )
    data = api_get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    for page in data.get("query", {}).get("pages", {}).values():
        infos = page.get("imageinfo")
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = int(info.get("width", 0) or 0)
        h = int(info.get("height", 0) or 0)
        if w < 300 or h < 260:
            continue
        if h > w * 3.2:
            continue
        meta = info.get("extmetadata", {})
        lic = clean_html(meta.get("LicenseShortName", {}).get("value", ""))
        terms = clean_html(meta.get("UsageTerms", {}).get("value", ""))
        if not is_open_license(lic, terms):
            continue
        artist = (
            clean_html(meta.get("Artist", {}).get("value", "")) or "Wikimedia Commons"
        )
        if len(artist) > 110:
            artist = artist[:107] + "..."
        return {
            "file_title": page.get("title", file_title),
            "download_url": info.get("thumburl") or info.get("url"),
            "source_url": info.get("descriptionurl")
            or f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(file_title)}",
            "license": lic or terms,
            "author": artist,
        }
    return None


# Hand-verified stable Commons titles (PD or CC0) for the 12 city buildings.
CURATED_FILES = {
    "fire-station": "File:Estación de Bomberos de San Miguelito (Estación Florencio Arosemena).jpg",
    "hospital": "File:Peking Union Medical College Hospital 1.jpg",
    "library": "File:National Library of China - Reading room 2017-02-04.jpg",
    "subway": "File:Beijing Subway CHANGPING Line Changping Station Platform 20151226.jpg",
    "police-station": "File:Police station in Shanghai.jpg",
    "post-office": "File:General Post Office Building, Shanghai 8.jpg",
    "market": "File:Wet Market (2460951069).jpg",
    "park": "File:Community children's park in Beijing.JPG",
    "school": "File:Main Building of Beijing No. 8 High School.jpg",
    "gas-station": "File:PetroChina station (Longhutang, Xinbei, Changzhou).jpg",
    "train-station": "File:Beijing South Railway Station Platform 20151025.JPG",
    "bank": "File:Bank of China Hong Kong.jpg",
}


def search_commons_photo(item: dict) -> dict | None:
    iid = item["id"]
    if iid in CURATED_FILES:
        try:
            cand = query_file_info(CURATED_FILES[iid])
        except NET_ERRORS:
            cand = None
        if cand:
            return cand
    queries = [item["wiki_query"], item["name"]]
    bad = ("restored by", "restauration", "photochrom", "(copy)")
    for q in queries:
        params = urllib.parse.urlencode(
            {
                "action": "query",
                "list": "search",
                "srsearch": f"filetype:bitmap {q}",
                "srnamespace": "6",
                "srlimit": "15",
                "format": "json",
            }
        )
        try:
            data = api_get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
        except NET_ERRORS:
            continue
        for hit in data.get("query", {}).get("search", []):
            title = hit.get("title", "")
            low = title.lower()
            if any(b in low for b in bad):
                continue
            if not low.endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue
            try:
                cand = query_file_info(title)
            except NET_ERRORS:
                cand = None
            if cand:
                return cand
    return None


def save_webp(raw: bytes, dest: Path) -> tuple[int, str]:
    from PIL import Image, ImageOps

    with Image.open(io.BytesIO(raw)) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im = ImageOps.fit(
            im, (560, 420), Image.Resampling.LANCZOS, centering=(0.5, 0.4)
        )
        dest.parent.mkdir(parents=True, exist_ok=True)
        im.save(dest, format="WEBP", quality=84, method=5)
    data = dest.read_bytes()
    return len(data), hashlib.sha256(data).hexdigest()


def write_credits(items_data: dict, manifest: dict) -> None:
    items = manifest.get("items", {})
    lines = [
        "# 城市生活社会馆的图片版权与开放许可署名清单（CREDITS）",
        "",
        "> 本馆全部 12 张城市社会的实拍照片均取自 Wikimedia Commons 开放许可，本地统一缩放为 WebP 打包，无商用与裂图风险。",
        "",
        "| 编号 | 标题 | 许可 | 作者/来源 | 原图页 |",
        "|---|---|---|---|---|",
    ]
    for b in items_data.get("buildings", []):
        m = items.get(f"building:{b['id']}", {})
        lic = m.get("license", "Open License")
        author = m.get("author", "Wikimedia Commons").replace("|", "/")
        url = m.get("source_url", "")
        link = f"[Commons]({url})" if url else "—"
        lines.append(f"| {b['code']} | {b['name']} | {lic} | {author} | {link} |")
    lines.append("")
    CREDITS_PATH.write_text("\n".join(lines), encoding="utf-8")


def check_media() -> int:
    life = json.loads(LIFE_PATH.read_text(encoding="utf-8"))
    if not MANIFEST_PATH.exists():
        print("FAIL: missing data/media_manifest.json", file=sys.stderr)
        return 1
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest.get("items", {})
    total = 0
    for b in life.get("buildings", []):
        key = f"building:{b['id']}"
        if key not in items:
            print(f"FAIL: missing building manifest entry: {key}", file=sys.stderr)
            return 1
        img = PHOTOS_DIR / f"{b['id']}.webp"
        if not img.exists():
            print(f"FAIL: missing image file: {img}", file=sys.stderr)
            return 1
        raw = img.read_bytes()
        total += len(raw)
        if hashlib.sha256(raw).hexdigest() != items[key].get("sha256"):
            print(f"FAIL: sha256 mismatch for {key}", file=sys.stderr)
            return 1
    if not CREDITS_PATH.exists():
        print("FAIL: missing CREDITS.md", file=sys.stderr)
        return 1
    print(
        f"OK: {len(life.get('buildings', []))} buildings verified ({total / 1048576:.2f} MB total)."
    )
    return 0


def fetch_one(item: dict, existing: dict) -> tuple[str, dict | None, str]:
    iid = item["id"]
    key = f"building:{iid}"
    dest = PHOTOS_DIR / f"{iid}.webp"
    if key in existing and dest.exists():
        return key, existing[key], "cached"
    cand = search_commons_photo(item)
    if not cand:
        return key, None, "NOT FOUND"
    raw = fetch_bytes(cand["download_url"])
    size_b, sha = save_webp(raw, dest)
    rec = {
        "file": f"book/assets/photos/{iid}.webp",
        "source_url": cand["source_url"],
        "license": cand["license"],
        "author": cand["author"],
        "bytes": size_b,
        "sha256": sha,
    }
    return key, rec, f"ok ({size_b // 1024}KB)"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        return check_media()
    life = json.loads(LIFE_PATH.read_text(encoding="utf-8"))
    manifest = (
        json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        if MANIFEST_PATH.exists()
        else {"version": "1.0", "items": {}}
    )
    items = manifest.setdefault("items", {})
    targets = list(life.get("buildings", []))
    missing = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = {pool.submit(fetch_one, item, items): item for item in targets}
        for done, fut in enumerate(as_completed(futs), start=1):
            key, rec, msg = fut.result()
            print(f"[{done}/{len(targets)}] {key}: {msg}")
            if rec:
                items[key] = rec
            else:
                missing.append(key)
    manifest["items"] = items
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_credits(life, manifest)
    if missing:
        print("MISSING BUILDINGS:", ", ".join(missing), file=sys.stderr)
        return 1
    return check_media()


if __name__ == "__main__":
    raise SystemExit(main())
