#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_SIX_RELEASES_CROSS_TEXTUAL_R29.json").read_text(encoding="utf-8"))
def read(url,blob):
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
    return raw

a=json.loads(read(p["source"][0]["url"],p["source"][0]["blob"]))
b=json.loads(read(p["source"][1]["url"],p["source"][1]["blob"]))
for r,s,w in (("76","1.9","mettā"),("83","2.7","karuṇā"),("90","3.7","muditā"),("97","4.7","upekkhā"),("104","5.7","animittā")):
    assert w+" cetovimuttī" in a["dn33:2.2."+r] and w+"cetovimuttī" in b["an6.13:"+s]
assert "asmimānasamugghāto" in a["dn33:2.2.111"] and "asmīti mānasamugghāto" in b["an6.13:6.7"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI TEXT R29: six exact scoped cross-text anchors preserving spacing/word variants.")
