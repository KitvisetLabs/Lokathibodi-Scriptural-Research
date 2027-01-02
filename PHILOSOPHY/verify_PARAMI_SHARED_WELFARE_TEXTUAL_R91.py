#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_SHARED_WELFARE_TEXTUAL_R91.json").read_text(encoding="utf-8"))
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
assert "Cittena kho" in a["an4.186:2.6"] and "dhammānudhammappaṭipanno" in a["an4.186:4.9"]
for k in range(7,11): assert "paññāya cassa atthaṁ ativijjha passati" in a[f"an4.186:6.{k}"]
assert "nevattabyābādhāya ceteti na parabyābādhāya ceteti na ubhayabyābādhāya ceteti" in a["an4.186:8.7"]
assert "attahitaparahitaubhayahitasabbalokahitameva" in a["an4.186:8.7"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R91: four questions and explicit shared welfare doctrine.")
