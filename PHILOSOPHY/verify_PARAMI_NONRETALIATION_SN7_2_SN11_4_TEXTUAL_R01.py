#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_NONRETALIATION_SN7_2_SN11_4_TEXTUAL_R01.json").read_text(encoding="utf-8"))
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

a,b,c=[json.loads(read(z["url"],z["blob"])) for z in p["source"]]
hits=0
for i in range(5,8):
    for j in range(1,5):
        x=a[f"sn7.2:{i}.{j}"];y=b[f"sn11.4:{i+5}.{j}"]
        if (i,j)==(7,4):
            assert x!=y and x.replace("”","’")==y
        else:
            assert x==y
            hits+=1
assert hits==p["exact"]==11
assert "nappaṭiggaṇhāma" in a["sn7.2:2.9"]
assert "devānamindassa" in b["sn11.4:1.8"]
assert "Kammavipāko" in c["an4.77:1.7"] and "acinteyyo" in c["an4.77:1.7"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI TEXT R01: 11 exact, one quote punctuation variant; no rank/retaliation mechanism.")
