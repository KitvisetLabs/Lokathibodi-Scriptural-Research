#!/usr/bin/env python3
"""Verify Pāli knowledge terms and pinned foundation anchors, not experience."""
import json, hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R12_KNOWLEDGE.json").read_text(encoding="utf-8"))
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
s=json.loads(read(p["source"]["url"],p["source"]["blob"]))
assert len(p["passages"])==10
for r in p["passages"]: assert r["token"].casefold() in s[r["segment"]].casefold(),r["id"]
assert len(p["maps"])==8
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert len(p["cases"])==4
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R12: 10 canonical tokens, 8 base anchors, 4 research distinction cases, 12 lanes.")
