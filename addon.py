from flask import Flask, Response, request
import json
import re
import os
import base64
import config
from scraper import scrape_all_sources

app = Flask(__name__)
app.secret_key = config.SESSION_SECRET

DEFAULT_CONFIG = {
    "qualities": ["4K", "1080p", "720p", "480p"],
    "providers": ["tpb", "bitsearch", "cpasbien", "torrent9"],
    "maxSize": 0,
    "minSeeds": 0,
    "language": "all",
    "sortBy": "seeds"
}



def get_manifest(user_config=None):
    cfg = user_config or DEFAULT_CONFIG
    return {
        "id": config.ADDON_ID,
        "version": config.ADDON_VERSION,
        "name": config.ADDON_NAME,
        "description": config.ADDON_DESCRIPTION,
        "types": config.SUPPORTED_TYPES,
        "catalogs": [],
        "resources": ["stream"],
        "idPrefixes": ["tt"],
        "behaviorHints": {
            "configurable": True,
            "configurationRequired": False
        }
    }


def respond_with_json(data):
    resp = Response(json.dumps(data), status=200, mimetype="application/json")
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return resp


def get_domain():
    return os.environ.get("REPLIT_DEV_DOMAIN", "localhost:5000")


def encode_config(cfg):
    return base64.urlsafe_b64encode(json.dumps(cfg).encode()).decode()


def decode_config(encoded):
    try:
        padding = 4 - len(encoded) % 4
        if padding != 4:
            encoded += "=" * padding
        return json.loads(base64.urlsafe_b64decode(encoded.encode()).decode())
    except Exception:
        return DEFAULT_CONFIG


def get_configure_page():
    domain = get_domain()
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Configure - {config.ADDON_NAME}</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * {{ box-sizing: border-box; }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                color: #fff;
                min-height: 100vh;
                margin: 0;
                padding: 20px;
            }}
            .container {{
                max-width: 700px;
                margin: 0 auto;
            }}
            h1 {{
                font-size: 2rem;
                text-align: center;
                background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
                margin-bottom: 10px;
            }}
            .subtitle {{
                text-align: center;
                color: #888;
                margin-bottom: 30px;
            }}
            .section {{
                background: rgba(255,255,255,0.05);
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 20px;
            }}
            .section h2 {{
                color: #667eea;
                font-size: 1.1rem;
                margin: 0 0 15px 0;
                padding-bottom: 10px;
                border-bottom: 1px solid rgba(255,255,255,0.1);
            }}
            .option-group {{
                display: flex;
                flex-wrap: wrap;
                gap: 10px;
            }}
            .option {{
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 10px 15px;
                background: rgba(255,255,255,0.05);
                border-radius: 8px;
                cursor: pointer;
                transition: all 0.2s;
            }}
            .option:hover {{
                background: rgba(255,255,255,0.1);
            }}
            .option input[type="checkbox"] {{
                width: 18px;
                height: 18px;
                accent-color: #667eea;
            }}
            .option label {{
                cursor: pointer;
                user-select: none;
            }}
            .form-group {{
                margin-bottom: 15px;
            }}
            .form-group label {{
                display: block;
                margin-bottom: 8px;
                color: #aaa;
            }}
            .form-group select, .form-group input {{
                width: 100%;
                padding: 12px;
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                background: rgba(255,255,255,0.05);
                color: #fff;
                font-size: 1rem;
            }}
            .form-group select:focus, .form-group input:focus {{
                outline: none;
                border-color: #667eea;
            }}
            .form-row {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
            }}
            .install-btn {{
                display: block;
                width: 100%;
                background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 18px;
                border: none;
                border-radius: 30px;
                font-size: 1.2rem;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s, box-shadow 0.2s;
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
                text-align: center;
                text-decoration: none;
                margin-top: 20px;
            }}
            .install-btn:hover {{
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
            }}
            .manifest-url {{
                margin-top: 20px;
                padding: 15px;
                background: rgba(0,0,0,0.3);
                border-radius: 8px;
                word-break: break-all;
                font-family: monospace;
                font-size: 0.85rem;
                color: #aaa;
            }}
            .copy-btn {{
                background: #667eea;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 5px;
                cursor: pointer;
                margin-top: 10px;
            }}
            .provider-icon {{
                width: 24px;
                height: 24px;
                border-radius: 4px;
                background: #333;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 12px;
                font-weight: bold;
            }}
            .quality-badge {{
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 0.8rem;
                font-weight: bold;
            }}
            .q-4k {{ background: #e74c3c; }}
            .q-1080p {{ background: #3498db; }}
            .q-720p {{ background: #2ecc71; }}
            .q-480p {{ background: #95a5a6; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>{config.ADDON_NAME}</h1>
            <p class="subtitle">Configure your preferences below</p>
            
            <form id="configForm">
                <div class="section">
                    <h2>Torrent Providers</h2>
                    <div class="option-group">
                        <div class="option">
                            <input type="checkbox" id="prov-yts" name="providers" value="yts" checked>
                            <div class="provider-icon">YTS</div>
                            <label for="prov-yts">YTS (Movies, High Quality)</label>
                        </div>
                        <div class="option">
                            <input type="checkbox" id="prov-tpb" name="providers" value="tpb" checked>
                            <div class="provider-icon">TPB</div>
                            <label for="prov-tpb">PirateBay (Movies & TV)</label>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>Quality Preferences</h2>
                    <div class="option-group">
                        <div class="option">
                            <input type="checkbox" id="q-4k" name="qualities" value="4K" checked>
                            <span class="quality-badge q-4k">4K</span>
                            <label for="q-4k">2160p / 4K / UHD</label>
                        </div>
                        <div class="option">
                            <input type="checkbox" id="q-1080p" name="qualities" value="1080p" checked>
                            <span class="quality-badge q-1080p">1080p</span>
                            <label for="q-1080p">Full HD</label>
                        </div>
                        <div class="option">
                            <input type="checkbox" id="q-720p" name="qualities" value="720p" checked>
                            <span class="quality-badge q-720p">720p</span>
                            <label for="q-720p">HD</label>
                        </div>
                        <div class="option">
                            <input type="checkbox" id="q-480p" name="qualities" value="480p">
                            <span class="quality-badge q-480p">480p</span>
                            <label for="q-480p">SD</label>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>Filters</h2>
                    <div class="form-row">
                        <div class="form-group">
                            <label for="maxSize">Max File Size (GB)</label>
                            <input type="number" id="maxSize" name="maxSize" value="0" min="0" step="1" placeholder="0 = No limit">
                        </div>
                        <div class="form-group">
                            <label for="minSeeds">Minimum Seeds</label>
                            <input type="number" id="minSeeds" name="minSeeds" value="0" min="0" step="1" placeholder="0 = No minimum">
                        </div>
                    </div>
                    <div class="form-group">
                        <label for="language">Preferred Language</label>
                        <select id="language" name="language">
                            <option value="all">All Languages</option>
                            <option value="english">English</option>
                            <option value="spanish">Spanish</option>
                            <option value="french">French</option>
                            <option value="german">German</option>
                            <option value="italian">Italian</option>
                            <option value="portuguese">Portuguese</option>
                            <option value="russian">Russian</option>
                            <option value="hindi">Hindi</option>
                            <option value="korean">Korean</option>
                            <option value="japanese">Japanese</option>
                            <option value="chinese">Chinese</option>
                        </select>
                    </div>
                </div>
                
                <div class="section">
                    <h2>Sorting</h2>
                    <div class="form-group">
                        <label for="sortBy">Sort Results By</label>
                        <select id="sortBy" name="sortBy">
                            <option value="seeds">Seeds (Most Popular)</option>
                            <option value="size_asc">Size (Smallest First)</option>
                            <option value="size_desc">Size (Largest First)</option>
                            <option value="quality">Quality (Best First)</option>
                        </select>
                    </div>
                </div>
                
                <button type="button" id="installBtn" class="install-btn">Install in Stremio</button>
                
                <div class="manifest-url" id="manifestUrl"></div>
                <button type="button" id="copyBtn" class="copy-btn" style="display:none;">Copy URL</button>
            </form>
        </div>
        
        <script>
            const domain = "{domain}";
            
            function getConfig() {{
                const qualities = Array.from(document.querySelectorAll('input[name="qualities"]:checked')).map(el => el.value);
                const providers = Array.from(document.querySelectorAll('input[name="providers"]:checked')).map(el => el.value);
                
                return {{
                    qualities: qualities.length > 0 ? qualities : ["1080p", "720p"],
                    providers: providers.length > 0 ? providers : ["tpb"],
                    maxSize: parseInt(document.getElementById('maxSize').value) || 0,
                    minSeeds: parseInt(document.getElementById('minSeeds').value) || 0,
                    language: document.getElementById('language').value,
                    sortBy: document.getElementById('sortBy').value
                }};
            }}
            
            function encodeConfig(config) {{
                return btoa(JSON.stringify(config)).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, '');
            }}
            
            function updateManifestUrl() {{
                const config = getConfig();
                const encoded = encodeConfig(config);
                const url = `https://${{domain}}/${{encoded}}/manifest.json`;
                document.getElementById('manifestUrl').textContent = url;
                document.getElementById('copyBtn').style.display = 'inline-block';
                return url;
            }}
            
            document.querySelectorAll('input, select').forEach(el => {{
                el.addEventListener('change', updateManifestUrl);
            }});
            
            document.getElementById('installBtn').addEventListener('click', function() {{
                const url = updateManifestUrl();
                window.location.href = 'stremio://' + url.replace('https://', '');
            }});
            
            document.getElementById('copyBtn').addEventListener('click', function() {{
                const url = document.getElementById('manifestUrl').textContent;
                navigator.clipboard.writeText(url);
                this.textContent = 'Copied!';
                setTimeout(() => this.textContent = 'Copy URL', 2000);
            }});
            
            updateManifestUrl();
        </script>
    </body>
    </html>
    """


@app.route("/")
def home():
    return get_configure_page()


@app.route("/configure")
def configure():
    return get_configure_page()


@app.route("/manifest.json")
def manifest_default():
    return respond_with_json(get_manifest(DEFAULT_CONFIG))


@app.route("/<config_str>/manifest.json")
def manifest_configured(config_str):
    user_config = decode_config(config_str)
    return respond_with_json(get_manifest(user_config))


@app.route("/stream/<content_type>/<content_id>.json")
def stream_default(content_type, content_id):
    return handle_stream(content_type, content_id, DEFAULT_CONFIG)


@app.route("/<config_str>/stream/<content_type>/<content_id>.json")
def stream_configured(config_str, content_type, content_id):
    user_config = decode_config(config_str)
    return handle_stream(content_type, content_id, user_config)


def handle_stream(content_type, content_id, user_config):
    if content_type not in config.SUPPORTED_TYPES:
        return respond_with_json({"streams": []})

    imdb_id = content_id.split(":")[0] if ":" in content_id else content_id

    season = None
    episode = None
    if content_type == "series" and ":" in content_id:
        parts = content_id.split(":")
        if len(parts) >= 3:
            try:
                season = int(parts[1])
                episode = int(parts[2])
            except ValueError:
                pass

    title = get_title_from_imdb(imdb_id, content_type)

    if not title:
        title = imdb_id

    links = scrape_all_sources(title,
                               content_type,
                               season,
                               episode,
                               providers=user_config.get(
                                   "providers", ["yts", "tpb"]))

    links = filter_results(links, user_config)
    links = sort_results(links, user_config.get("sortBy", "seeds"))

    streams = []
    for link in links:
        url = link.get("url", "")
        seeds = link.get("seeds", 0)
        size = link.get("size", "")

        if url.startswith("magnet:"):
            info_hash_match = re.search(r"btih:([a-fA-F0-9]+)", url)
            if info_hash_match:
                stream_obj = {
                    "name":
                    f"[{link.get('source', 'Torrent')}] {link.get('quality', '')}",
                    "title":
                    f"{size} | Seeds: {seeds}\n{link.get('title', 'Stream')[:60]}",
                    "infoHash": info_hash_match.group(1).lower(),
                    "behaviorHints": {
                        "bingeGroup":
                        f"torrent-{link.get('source', 'unknown')}"
                    }
                }
                streams.append(stream_obj)
        else:
            stream_obj = {
                "name": f"{link.get('source', 'Unknown')}",
                "title":
                f"{link.get('quality', 'Unknown')} - {link.get('title', 'Stream')}",
                "url": url
            }
            if url.endswith(".m3u8"):
                stream_obj["type"] = "hls"
            streams.append(stream_obj)

    return respond_with_json({"streams": streams})


def filter_results(links, user_config):
    filtered = []
    qualities = user_config.get("qualities", ["4K", "1080p", "720p", "480p"])
    max_size_gb = user_config.get("maxSize", 0)
    min_seeds = user_config.get("minSeeds", 0)
    language = user_config.get("language", "all")

    for link in links:
        quality = link.get("quality", "Unknown")
        if quality not in qualities and quality != "Unknown":
            continue

        if min_seeds > 0 and link.get("seeds", 0) < min_seeds:
            continue

        if max_size_gb > 0:
            size_str = link.get("size", "")
            size_gb = parse_size_to_gb(size_str)
            if size_gb > max_size_gb:
                continue

        if language != "all":
            title_lower = link.get("title", "").lower()
            if language not in title_lower and not is_likely_language(
                    title_lower, language):
                continue

        filtered.append(link)

    return filtered


def parse_size_to_gb(size_str):
    try:
        size_str = size_str.lower().replace(",", "")
        match = re.search(r"[\d.]+", size_str)
        if not match:
            return 0
        num = float(match.group())
        if "gb" in size_str:
            return num
        elif "mb" in size_str:
            return num / 1024
        elif "kb" in size_str:
            return num / (1024 * 1024)
    except Exception:
        pass
    return 0


def is_likely_language(title, language):
    lang_indicators = {
        "english": ["eng", "english", "en"],
        "spanish": ["esp", "spanish", "spa", "latino", "castellano"],
        "french": ["french", "fra", "vf", "vff"],
        "german": ["german", "ger", "deu"],
        "italian": ["italian", "ita"],
        "portuguese": ["portuguese", "por", "ptbr"],
        "russian": ["russian", "rus"],
        "hindi": ["hindi", "hin"],
        "korean": ["korean", "kor"],
        "japanese": ["japanese", "jap", "jpn"],
        "chinese": ["chinese", "chi", "mandarin"]
    }

    indicators = lang_indicators.get(language, [])
    return any(ind in title for ind in indicators)


def sort_results(links, sort_by):
    quality_order = {"4K": 0, "1080p": 1, "720p": 2, "480p": 3, "Unknown": 4}

    if sort_by == "seeds":
        return sorted(links, key=lambda x: x.get("seeds", 0), reverse=True)
    elif sort_by == "size_asc":
        return sorted(links, key=lambda x: parse_size_to_gb(x.get("size", "")))
    elif sort_by == "size_desc":
        return sorted(links,
                      key=lambda x: parse_size_to_gb(x.get("size", "")),
                      reverse=True)
    elif sort_by == "quality":
        return sorted(
            links,
            key=lambda x: quality_order.get(x.get("quality", "Unknown"), 5))

    return links


def get_title_from_imdb(imdb_id, content_type="movie"):
    import requests as req

    try:
        url = f"https://v3-cinemeta.strem.io/meta/{content_type}/{imdb_id}.json"
        response = req.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get("meta", {}).get("name")
    except Exception:
        pass

    other_type = "series" if content_type == "movie" else "movie"
    try:
        url = f"https://v3-cinemeta.strem.io/meta/{other_type}/{imdb_id}.json"
        response = req.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return data.get("meta", {}).get("name")
    except Exception:
        pass

    return None


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
