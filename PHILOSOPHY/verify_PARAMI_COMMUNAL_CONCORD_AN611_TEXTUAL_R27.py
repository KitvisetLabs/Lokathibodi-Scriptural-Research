#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_COMMUNAL_CONCORD_AN611_TEXTUAL_R27.json").read_text(encoding="utf-8"))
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
for r,w in (("1.3","kāyakammaṁ"),("2.1","vacīkammaṁ"),("3.1","manokammaṁ"),("4.1","sādhāraṇabhogī"),("5.1","sīlasāmaññagato"),("6.1","diṭṭhisāmaññagato")):
    assert w in a["an6.11:"+r] and w in b["an6.12:"+r]
assert "āvi ceva raho ca" in a["an6.11:2.1"] and "…pe…" in b["an6.12:2.1"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI TEXT R27: six lexical parallels with full/abbreviated speech distinction.")
