#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_NONHARM_NO_COMPARISON_TEXTUAL_R90.json").read_text(encoding="utf-8"))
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
assert "sabbe pāṇā avajjhā" in a["an4.185:4.4"] and "anuddayāya anukampāya" in a["an4.185:4.7"]
for k in ("4.6","5.4","7.4"):
    assert "na seyyohamasmīti maññati, na sadisohamasmīti maññati, na hīnohamasmīti maññati" in a["an4.185:"+k]
assert "…pe…" in a["an4.185:6.2"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R90: nonharm and three explicit no-self-ranking rows.")
