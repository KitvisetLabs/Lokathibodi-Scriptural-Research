#!/usr/bin/env python3
"""Verify canonical designation passages and exact base anchors, not human status."""
import json
import hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
p = json.loads(Path(__file__).with_name("LKL_WP05_R06_PERSON.json").read_text(encoding="utf-8"))
def read(url, blob):
    url = url.replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as f:
                raw = f.read()
            break
        except HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
        except (URLError, TimeoutError):
            if attempt == 4:
                raise
        sleep(2 ** attempt)
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob, url
    return raw.decode("utf-8")
s = {r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["sources"]}
assert len(s) == 3
assert len(p["enumeration"]) == 6
for r in p["enumeration"]:
    assert len(s[r["source"]][r["segment"]].split(",")) == r["count"], r["id"]
assert len(p["passages"]) == 8
for r in p["passages"]:
    assert r["token"].casefold() in s[r["source"]][r["segment"]].casefold(), r["id"]
ids = {r["id"] for r in p["enumeration"] + p["passages"]}
assert len(ids) == 14
assert len(p["maps"]) == 6
for r in p["maps"]:
    assert r["anchor"] in read(r["url"],r["blob"]), r["id"]
    assert set(r["source_ids"]) <= ids
assert {r["lane"] for r in p["lanes"]} == set(range(1,13))
print("R06: 6 enumerations, 8 passage tokens, 6 pinned base anchors and 12 lane statuses verified.")
