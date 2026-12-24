"""Small JSON-over-HTTPS helper: gzip, retries with backoff, and errors that say which source failed."""
import gzip
import json
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "opportunity-radar/0.1"
DEFAULT_RETRIES = 2


class SourceError(Exception):
    """A source could not be read. Carries enough to tell 'blocked' from 'broken'."""

    def __init__(self, source, url, status, detail):
        self.source, self.url, self.status, self.detail = source, url, status, detail
        super().__init__(f"{source}: HTTP {status or 'n/a'} {detail}"[:300])

    def as_dict(self):
        return {"source": self.source, "url": self.url, "status": self.status, "detail": self.detail[:200]}


def build_url(url, params=None):
    if not params:
        return url
    clean = {k: v for k, v in params.items() if v is not None}
    return url + ("&" if "?" in url else "?") + urllib.parse.urlencode(clean)


def get_json(url, params=None, source="http", headers=None, timeout=25, retries=None, pause=1.5,
             retry_on=(429, 500, 502, 503, 504)):
    retries = DEFAULT_RETRIES if retries is None else retries
    full = build_url(url, params)
    hdrs = {"User-Agent": UA, "Accept": "application/json", "Accept-Encoding": "gzip"}
    hdrs.update(headers or {})
    req = urllib.request.Request(full, headers=hdrs)
    last = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
            if raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            return json.loads(raw.decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            body = b""
            try:
                body = e.read()[:300]
                if body[:2] == b"\x1f\x8b":
                    body = gzip.decompress(body)[:300]
            except Exception:
                pass
            last = SourceError(source, full, e.code, body.decode("utf-8", "replace"))
            if e.code not in retry_on:
                raise last
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            last = SourceError(source, full, None, f"{type(e).__name__}: {e}")
        if attempt < retries:
            time.sleep(pause * (2 ** attempt))
    raise last
