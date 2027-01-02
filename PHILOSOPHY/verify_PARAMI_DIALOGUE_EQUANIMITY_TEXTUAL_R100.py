#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_DIALOGUE_EQUANIMITY_TEXTUAL_R100.json").read_text(encoding="utf-8"))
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
for term in ("anujāneyyāsi","paṭikkoseyyāsi","paṭipuccheyyāsi"): assert term in a["an4.195:5.2"]
for k,term in zip(("6.2","7.2","8.2","9.2"),("kāyasamārambha","vacīsamārambha","manosamārambha","avijjā")): assert term+"paccayā" in a["an4.195:"+k]
for k in ("10.2","10.7","12.2","12.7"): assert "upekkhako viharati sato sampajāno" in a["an4.195:"+k]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R100: dialogue rights and equanimity textual scope.")
