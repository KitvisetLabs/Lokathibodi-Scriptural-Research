#!/usr/bin/env python3
"""Check pinned variant tokens and base anchors, not external edition authentication."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R13_VARIANT.json").read_text(encoding="utf-8"))
def read(url,blob):
    url=url.replace("https://github.com/","https://raw.githubusercontent.com/").replace("/blob/","/")
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob,url
    return raw.decode("utf-8")
s=json.loads(read(p["primary"]["url"],p["primary"]["blob"]))
assert len(p["pinned_rows"])==3 and sum(len(r["tokens"]) for r in p["pinned_rows"])==6
for r in p["pinned_rows"]:
    assert all(t in s[r["segment"]] for t in r["tokens"]),r["id"]
assert len({r["id"] for r in p["external_witnesses"]})==3
assert len(p["other_witness_rows"])==5
assert {r["source"] for r in p["other_witness_rows"]}=={r["id"] for r in p["external_witnesses"]}
assert len(p["maps"])==5
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert p["revision"]["empirical"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R13: six pinned text tokens, five actual base anchors and five manually located external variant rows (schema only).")
