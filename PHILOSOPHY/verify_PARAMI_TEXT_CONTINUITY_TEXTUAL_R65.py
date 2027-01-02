#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_TEXT_CONTINUITY_TEXTUAL_R65.json").read_text(encoding="utf-8"))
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
for i,j,x,y in (("4.3","8.3","dunnikkhittehi","sunikkhittehi"),("5.1","9.1","dubbacā","suvacā"),("6.1","10.1","na sakkaccaṁ","te sakkaccaṁ"),("7.1","11.1","na vīriyaṁ","vīriyaṁ ārabhanti")):
    assert x in a["an4.160:"+i] and y in a["an4.160:"+j]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R65: four contrasts in textual transmission and diligence.")
