#!/usr/bin/env python3
"""Verify actual primary methodological passages and foundation anchors."""
import json
import hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
p = json.loads(Path(__file__).with_name("LKL_WP05_R10_METHOD.json").read_text(encoding="utf-8"))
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
assert len(s) == 4 and len({r["id"] for r in p["passages"]}) == 14
for r in p["passages"]:
    assert r["token"].casefold() in s[r["source"]][r["segment"]].casefold(), r["id"]
assert len(p["method_steps"]) == 5
assert all(set(r["source_ids"]) <= {q["id"] for q in p["passages"]} for r in p["method_steps"])
assert len({r["id"] for r in p["maps"]}) == 6
for r in p["maps"]:
    assert r["anchor"] in read(r["url"],r["blob"]), r["id"]
assert len(p["cases"]) == 4 and all(r["result"] == "REJECTED" and r["base"] in {x["id"] for x in p["maps"]} for r in p["cases"])
assert {r["lane"] for r in p["lane_status"]} == set(range(1,13))
print("R10: 14 primary tokens, 6 pinned base anchors, 5 mapped method steps and 4 scoped negative-case records. No empirical inference.")
