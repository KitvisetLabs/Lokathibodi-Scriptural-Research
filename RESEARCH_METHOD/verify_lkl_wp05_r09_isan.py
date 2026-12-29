#!/usr/bin/env python3
"""Verify pinned canonical text and base files; not community fieldwork."""
import json
import hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
p = json.loads(Path(__file__).with_name("LKL_WP05_R09_ISAN.json").read_text(encoding="utf-8"))
def read(url, blob):
    url = url.replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as f:
                raw = f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt == 4:
                raise
        except (URLError, TimeoutError):
            if attempt == 4:
                raise
        sleep(2 ** attempt)
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob, url
    return raw.decode("utf-8")
s = {r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["sources"]}
assert len(s) == 2 and len(p["passages"]) == 7
for r in p["passages"]:
    assert r["token"].casefold() in s[r["source"]][r["segment"]].casefold(), r["id"]
assert len({r["id"] for r in p["maps"]}) == 5
for r in p["maps"]:
    assert r["anchor"] in read(r["url"],r["blob"]), r["id"]
assert len({r["id"] for r in p["culture_sources"]}) == 3
assert len({r["id"] for r in p["observations"]}) == 6
assert {r["source"] for r in p["observations"]} == {r["id"] for r in p["culture_sources"]}
assert {r["lane"] for r in p["lane_status"]} == set(range(1,13))
print("R09: 7 primary text tokens, 5 pinned corpus anchors and 6 linked institutional observations. No fieldwork or efficacy test.")
