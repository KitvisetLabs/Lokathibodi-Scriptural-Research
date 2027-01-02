#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_FEAR_NONATTACHMENT_TEXTUAL_R89.json").read_text(encoding="utf-8"))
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
for (k,l),(b,c) in zip(p["pairs"],(("kāmesu avītarāgo","kāmesu vītarāgo"),("kāye avītarāgo","kāye vītarāgo"),("akatakalyāṇo","akatapāpo"),("kaṅkhī hoti","akaṅkhī hoti"))):
    assert b in a["an4.184:"+k] and c in a["an4.184:"+l]
for k in ("3.3","4.2","5.2","6.2","7.3","8.2","9.2","10.2"):
    assert "gāḷho rogātaṅko phusati" in a["an4.184:"+k]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R89: four doctrinal pairs, illness in both groups.")
