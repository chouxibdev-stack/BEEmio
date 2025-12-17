import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
import re
from cachetools import TTLCache
import config

cache = TTLCache(maxsize=config.CACHE_MAXSIZE, ttl=config.CACHE_TTL)


def get_headers():
    return {
        "User-Agent": config.USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Connection": "keep-alive",
    }


def fetch_page(url):
    try:
        r = requests.get(url, headers=get_headers(), timeout=config.REQUEST_TIMEOUT)
        r.raise_for_status()
        return r.text
    except Exception as e:
        print(f"Fetch error {url}: {e}")
        return None


# ---------- COMMON HELPERS ----------

def create_magnet_link(info_hash, name):
    trackers = [
        "udp://tracker.opentrackr.org:1337/announce",
        "udp://tracker.openbittorrent.com:80/announce",
        "udp://tracker.torrent.eu.org:451/announce",
        "udp://open.stealth.si:80/announce"
    ]
    tr = "&".join([f"tr={quote(t)}" for t in trackers])
    return f"magnet:?xt=urn:btih:{info_hash}&dn={quote(name)}&{tr}"


def format_size(size):
    if size < 1024:
        return f"{size} B"
    if size < 1024**2:
        return f"{size/1024:.1f} KB"
    if size < 1024**3:
        return f"{size/1024**2:.1f} MB"
    return f"{size/1024**3:.2f} GB"


def detect_quality(text):
    t = text.lower()
    if re.search(r"2160p|4k|uhd", t): return "4K"
    if re.search(r"1080p", t): return "1080p"
    if re.search(r"720p", t): return "720p"
    if re.search(r"480p", t): return "480p"
    return "Unknown"


# ---------- API PROVIDERS ----------

def search_bitsearch(query, content_type="movie", season=None, episode=None):
    cache_key = f"bitsearch:{query}:{season}:{episode}"
    if cache_key in cache:
        return cache[cache_key]

    if content_type == "series" and season and episode:
        query = f"{query} S{season:02d}E{episode:02d}"

    url = f"https://bitsearch.to/api/v1/search?q={quote(query)}&limit=10&sort=seeders"
    links = []

    try:
        data = requests.get(url, headers=get_headers(), timeout=10).json()
        for t in data.get("torrents", []):
            links.append({
                "url": create_magnet_link(t["hash"], t["name"]),
                "title": t["name"],
                "quality": detect_quality(t["name"]),
                "source": "BitSearch",
                "seeds": int(t.get("seeders", 0)),
                "size": format_size(int(t.get("size", 0)))
            })
    except Exception as e:
        print("BitSearch error:", e)

    cache[cache_key] = links
    return links


def search_piratebay(query, content_type="movie", season=None, episode=None):
    if content_type == "series" and season and episode:
        query = f"{query} S{season:02d}E{episode:02d}"

    url = f"https://apibay.org/q.php?q={quote(query)}"
    links = []

    try:
        data = requests.get(url, timeout=10).json()
        for t in data[:10]:
            if t.get("id") == "0": continue
            links.append({
                "url": create_magnet_link(t["info_hash"], t["name"]),
                "title": t["name"],
                "quality": detect_quality(t["name"]),
                "source": "TPB",
                "seeds": int(t.get("seeders", 0)),
                "size": format_size(int(t.get("size", 0)))
            })
    except Exception as e:
        print("TPB error:", e)

    return links


# ---------- FRENCH PROVIDERS ----------

def search_cpasbien(query, content_type="movie", season=None, episode=None):
    if content_type == "series" and season and episode:
        query = f"{query} S{season:02d}E{episode:02d}"

    html = fetch_page(f"https://www.cpasbien.recherche/{quote(query)}")
    if not html:
        return []

    soup = BeautifulSoup(html, "lxml")
    links = []

    for row in soup.select("div.data")[:10]:
        a = row.select_one("a")
        if not a: continue

        detail = fetch_page(a["href"])
        if not detail: continue

        s = BeautifulSoup(detail, "lxml")
        magnet = s.select_one("a[href^='magnet:']")
        if not magnet: continue

        title = a.text.strip()
        links.append({
            "url": magnet["href"],
            "title": title,
            "quality": detect_quality(title),
            "source": "Cpasbien",
            "seeds": 0,
            "size": "Unknown"
        })

    return links


def search_torrent9(query, content_type="movie", season=None, episode=None):
    if content_type == "series" and season and episode:
        query = f"{query} S{season:02d}E{episode:02d}"

    html = fetch_page(f"https://www.torrent9.fm/search_torrent/{quote(query)}.html")
    if not html:
        return []

    soup = BeautifulSoup(html, "lxml")
    links = []

    for row in soup.select("tbody tr")[:10]:
        title_el = row.select_one("td:nth-child(1) a")
        magnet = row.select_one("a[href^='magnet:']")
        if not title_el or not magnet:
            continue

        title = title_el.text.strip()
        links.append({
            "url": magnet["href"],
            "title": title,
            "quality": detect_quality(title),
            "source": "Torrent9",
            "seeds": 0,
            "size": "Unknown"
        })

    return links


# ---------- AGGREGATOR ----------

def scrape_all_sources(query, content_type="movie", season=None, episode=None, providers=None):
    providers = providers or [
        "tpb", "bitsearch", "cpasbien", "torrent9"
    ]

    results = []

    if "tpb" in providers:
        results += search_piratebay(query, content_type, season, episode)

    if "bitsearch" in providers:
        results += search_bitsearch(query, content_type, season, episode)

    if "cpasbien" in providers:
        results += search_cpasbien(query, content_type, season, episode)

    if "torrent9" in providers:
        results += search_torrent9(query, content_type, season, episode)

    return sorted(results, key=lambda x: x["seeds"], reverse=True)
