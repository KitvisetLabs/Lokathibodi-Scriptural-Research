#!/usr/bin/env python3
"""Check pinned pinned comparison and edition collation register and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R27_EDITION_COLLATION.json").read_text(encoding="utf-8"))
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
assert len(p["pinned_rows"])==9 and sum(len(r["tokens"]) for r in p["pinned_rows"])==10
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
assert s["vb17:56.2"]==s["vb17:57.2"] and s["vb17:56.3"]!=s["vb17:57.3"] and s["vb17:56.4"]!=s["vb17:57.4"]
w={r["id"]:(r["self"],r["following"]) for r in p["witnesses"]}
assert w=={"MS":("equal","omāna"),"PTS":("inferior","māna"),"THAI":("inferior","omāna"),"VRI":("equal","omāna")} and len(set(w.values()))==3
assert len(p["negative_cases"])==3 and len(p["maps"])==len(p["cases"])==5
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R27: ten pinned term checks, four recorded digital witness tuples (external manually collated), three distinct readings, five source anchors, 12 lanes.")
