import os

ADDON_ID = "community.stremio.scraper"
ADDON_NAME = "chxb Strem"
ADDON_VERSION = "1.1.0"
ADDON_DESCRIPTION = "Multi-provider Stremio torrent addon (EN + FR)"

SUPPORTED_TYPES = ["movie", "series"]

# REQUIRED FOR HTML SCRAPERS
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

REQUEST_TIMEOUT = 10

CACHE_TTL = 3600
CACHE_MAXSIZE = 1000
