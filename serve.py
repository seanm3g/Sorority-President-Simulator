"""Local dev server that never lets the browser cache the game.

python -m http.server sends Last-Modified but no Cache-Control, so browsers
heuristically cache index.html and keep showing an older build after edits.
"""
import http.server
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8800


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def send_head(self):
        # Drop conditional headers so we never answer 304 with a stale copy.
        for h in ("If-Modified-Since", "If-None-Match"):
            if h in self.headers:
                del self.headers[h]
        return super().send_head()


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = False  # refuse to share a port with a stale server


if __name__ == "__main__":
    with Server(("", PORT), NoCacheHandler) as httpd:
        print(f"Serving with no-cache on http://localhost:{PORT}/")
        httpd.serve_forever()
