#!/usr/bin/env python3
"""Check pinned effort terms and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R14_EFFORT.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary"]}
assert len(sources)==2 and len(p["pinned_rows"])==10
assert sum(len(r["tokens"]) for r in p["pinned_rows"])==23
for r in p["pinned_rows"]:
    assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
assert len(p["maps"])==6 and len(p["cases"])==6
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R14: 23 exact pinned terms, 6 actual base anchors, 6 method cases; 12 lanes; no efficacy claim.")
