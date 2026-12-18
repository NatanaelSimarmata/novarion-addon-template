import json
import os
import re
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8715"))
TRACKS_FILE = os.environ.get("TRACKS_FILE", os.path.join(os.path.dirname(__file__), "tracks.json"))
MANIFEST = {
    "id": "novarion-addon-template",
    "name": "Template Addon",
    "version": "1.0.0",
    "description": "Contoh addon paling sederhana: katalog dari berkas tracks.json milikmu.",
    "author": "Novarion Cosmos",
    "resources": ["search", "stream"],
    "allowDownloads": 1,
    "settings": [
        {
            "key": "quality",
            "label": "Kualitas",
            "options": [
                {"value": "high", "label": "High (MP3/Ogg)"},
                {"value": "low", "label": "Low (MP3/Ogg)"},
            ],
        }
    ],
}
LOSSLESS = {"flac", "wav", "wave", "aiff", "aif", "dsf", "dff", "ape", "wv", "tta", "alac"}


def load_tracks():
    with open(TRACKS_FILE, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, list) else []


def matches(query, title, artist):
    words = [w for w in re.split(r"\W+", query.lower()) if len(w) > 1]
    haystack = (title + " " + artist).lower()
    return all(w in haystack for w in words) if words else True


def search(query, quality):
    found = []
    for entry in load_tracks():
        fmt = str(entry.get("format") or "").lower()
        if quality == "lossless" and fmt not in LOSSLESS:
            continue
        if quality == "low" and fmt in LOSSLESS:
            continue
        title = str(entry.get("title") or "").strip()
        artist = str(entry.get("artist") or "").strip()
        if not title or not entry.get("id") or not matches(query, title, artist):
            continue
        track = {"id": str(entry["id"]), "title": title, "artist": artist, "format": fmt}
        if isinstance(entry.get("duration"), (int, float)) and entry["duration"] > 0:
            track["duration"] = entry["duration"]
        found.append(track)
    return found[:25]


def stream(ident):
    for entry in load_tracks():
        if str(entry.get("id")) == ident:
            url = str(entry.get("url") or "")
            if url.startswith("https://") or url.startswith("http://"):
                return {"url": url, "format": str(entry.get("format") or "").lower()}
    return None


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        path = parsed.path.rstrip("/") or "/"
        try:
            if path == "/manifest.json":
                self.send_json(200, MANIFEST)
            elif path == "/search":
                query = (params.get("q") or [""])[0].strip()
                title = (params.get("title") or [""])[0].strip()
                artist = (params.get("artist") or [""])[0].strip()
                quality = (params.get("quality") or ["lossless"])[0].strip().lower()
                if not query and title:
                    found = search((title + " " + artist).strip(), "high")
                    if found:
                        result = stream(found[0]["id"])
                        payload = {"url": result["url"], "format": result["format"]}
                        if "duration" in found[0]:
                            payload["duration"] = found[0]["duration"]
                        self.send_json(200, payload)
                    else:
                        self.send_json(200, {})
                else:
                    self.send_json(200, {"tracks": search(query, quality) if query else []})
            elif path.startswith("/stream/"):
                result = stream(urllib.parse.unquote(path[len("/stream/"):]))
                if result:
                    self.send_json(200, result)
                else:
                    self.send_json(404, {"error": "trek tidak ditemukan"})
            elif path == "/":
                self.send_json(200, {"name": MANIFEST["name"], "manifest": "/manifest.json"})
            else:
                self.send_json(404, {"error": "tidak ditemukan"})
        except Exception as exc:
            self.send_json(502, {"error": str(exc)})

    def log_message(self, fmt, *args):
        print(self.address_string(), fmt % args)


if __name__ == "__main__":
    print("Template Addon di http://" + HOST + ":" + str(PORT) + "/manifest.json")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
