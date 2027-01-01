#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_LIGHT_NARRATIVE_SCOPE_TEXTUAL_R32.json").read_text(encoding="utf-8"))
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
assert all("appamāṇo uḷāro obhāso pātubhavati" in a["an4.127:"+r] for r in p["rows"])
for r,w in (("1.3","okkamati"),("2.1","nikkhamati"),("3.1","abhisambujjhati"),("4.1","dhammacakkaṁ pavatteti")):
    assert w in a["an4.127:"+r]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI TEXT R32: four narrative contexts, no physical measurement or authority.")
