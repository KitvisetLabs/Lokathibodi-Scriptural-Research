#!/usr/bin/env python3
"""Verify Pāli references and corpus anchors; not a reader or clinical test."""
import json
import hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
p = json.loads(Path(__file__).with_name("LKL_WP05_R08_NARRATIVE.json").read_text(encoding="utf-8"))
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
assert len(s) == 2 and len(p["beats"]) == 8 and len(p["vb_passages"]) == 4
for r in p["beats"] + p["vb_passages"]:
    assert r["token"].casefold() in s[r["source"]][r["segment"]].casefold(), r["id"]
assert [len(r["segments"]) for r in p["vb_groups"]] == [3,9,7]
assert {v for r in p["vb_groups"] for v in r["segments"]} == {f"vb17:1.{v}" for v in range(49,68)}
assert all(s["VB17"][v].strip() for r in p["vb_groups"] for v in r["segments"])
assert len({r["id"] for r in p["maps"]}) == 7
for r in p["maps"]:
    assert r["anchor"] in read(r["url"],r["blob"]), r["id"]
assert {r["lane"] for r in p["lane_status"]} == set(range(1,13))
assert p["narrative_prototype"]["status"] == "NONCANONICAL_CRAFT_DEMONSTRATION"
print("R08: 8 narrative tokens, 19 comparative headings, 4 doctrinal tokens, 7 actual foundation anchors; no reader experiment.")
