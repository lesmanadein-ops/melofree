#!/usr/bin/env python3
"""Fetch latest videos from YouTube public RSS feeds without API keys."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANNELS_FILE = ROOT / "channels.json"
OUT_FILE = ROOT / "playlist.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; MeloFreeBot/1.0)"}


def fetch_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def resolve_channel_id(entry: dict) -> str:
    cid = (entry.get("channel_id") or "").strip()
    if cid.startswith("UC"):
        return cid
    handle = (entry.get("handle") or "").strip()
    if not handle:
        return ""
    if not handle.startswith("@"):
        handle = "@" + handle
    page_url = f"https://www.youtube.com/{handle}"
    html = fetch_text(page_url)
    for pat in (
        r'"channelId":"(UC[A-Za-z0-9_-]{22})"',
        r'channel_id=(UC[A-Za-z0-9_-]{22})',
        r'"externalId":"(UC[A-Za-z0-9_-]{22})"',
    ):
        m = re.search(pat, html)
        if m:
            return m.group(1)
    return ""


def parse_rss(xml_text: str, entry: dict, limit: int = 12) -> list[dict]:
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "yt": "http://www.youtube.com/xml/schemas/2015",
        "media": "http://search.yahoo.com/mrss/",
    }
    root = ET.fromstring(xml_text)
    items = []
    for node in root.findall("atom:entry", ns)[:limit]:
        vid_el = node.find("yt:videoId", ns)
        title_el = node.find("atom:title", ns)
        pub_el = node.find("atom:published", ns)
        if vid_el is None or title_el is None:
            continue
        vid = (vid_el.text or "").strip()
        title = (title_el.text or "").strip()
        pub = (pub_el.text or "")[:10] if pub_el is not None else "2026"
        if not vid or not title:
            continue
        items.append({
            "id": f"sync_{vid}",
            "title": title,
            "genre": entry.get("genre", "Dracin"),
            "badge": entry.get("badge", "NEW"),
            "rating": pub,
            "year": pub[:4] if len(pub) >= 4 else "2026",
            "published": pub,
            "poster": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            "synopsis": f"Rilis {pub} dari {entry.get('name', 'YouTube')}.",
            "episodes": [
                {
                    "title": "Tonton Sekarang",
                    "videoUrl": f"https://www.youtube.com/watch?v={vid}",
                    "duration": 60,
                    "lines": [],
                }
            ],
        })
    return items


def main() -> None:
    channels = json.loads(CHANNELS_FILE.read_text(encoding="utf-8"))
    all_items = []
    seen = set()

    for ch in channels:
        name = ch.get("name", "channel")
        try:
            cid = resolve_channel_id(ch)
            if not cid:
                print(f"[SKIP] Cannot resolve channel ID for {name}")
                continue
            rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
            xml_text = fetch_text(rss_url)
            parsed = parse_rss(xml_text, ch, limit=12)
            print(f"[OK] {name}: {len(parsed)} videos")
            for item in parsed:
                if item["id"] not in seen:
                    seen.add(item["id"])
                    all_items.append(item)
        except Exception as exc:
            print(f"[WARN] Failed {name}: {exc}")

    all_items.sort(key=lambda x: x.get("published", ""), reverse=True)
    if all_items:
        OUT_FILE.write_text(json.dumps(all_items[:60], ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[DONE] Wrote {min(len(all_items), 60)} items to {OUT_FILE.name}")
    else:
        print("[WARN] No new items fetched; keeping existing playlist.json")


if __name__ == "__main__":
    main()
