#!/usr/bin/env python3
"""Verify pinned passage tokens and base-file anchor locations; not empirical validation."""
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
import hashlib
import json

p = json.loads(Path(__file__).with_name("LKL_WP05_R04_REGISTER.json").read_text(encoding="utf-8"))
def read_pinned_url(url):
    """Retry only transient transport/server errors; callers still verify the exact blob."""
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as f:
                return f.read()
        except HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
        except (URLError, TimeoutError):
            if attempt == 4:
                raise
        sleep(2 ** attempt)

def fetch(url, blob):
    url = url.replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    raw = read_pinned_url(url)
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob, url
    return raw.decode("utf-8")
s = {r["id"]: json.loads(fetch(r["url"], r["blob"])) for r in p["sources"]}
assert len(s) == 6
ids = {r["id"] for r in p["passages"]}
assert len(ids) == 16
hits = 0
for r in p["passages"]:
    text = s[r["source"]][r["segment"]].casefold()
    for token in r["tokens"]:
        assert token.casefold() in text, (r["id"], token)
        hits += 1
assert hits == p["checks"]["token_count"] == 34
assert len(s["PAT"]["patthana1.1:2.1"].split(",")) == 24
assert len(s["VB1"]["vb1:2.2"].split(",")) == 5
assert all(x in ids for x in ("A03","A04","A05","A06"))
assert len({r["id"] for r in p["mappings"]}) == 11
for r in p["mappings"]:
    body = fetch(r["url"], r["blob"])
    assert r["anchor"].casefold() in body.casefold(), r["id"]
    assert set(r["passage_ids"]) <= ids
assert {r["lane"] for r in p["lanes"]} == set(range(1, 13))
print("R04: 34 passage tokens, 11 pinned base file anchors, 24 conditions, 5 aggregates, 4 orientations, 12 lanes; textual check only.")
