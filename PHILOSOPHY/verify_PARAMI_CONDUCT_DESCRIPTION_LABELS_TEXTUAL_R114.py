#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_CONDUCT_DESCRIPTION_LABELS_TEXTUAL_R114.json").read_text(encoding="utf-8"))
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

a,b=[json.loads(read(s["url"],s["blob"])) for s in p["source"]]
for k in p["exact"]:assert a["an4.209:"+k]==b["an4.207:"+k]
assert a["an4.209:3.2"].replace("Idha bhikkhave","Idha, bhikkhave")==b["an4.207:3.2"]
assert "pāpadhammo" in a["an4.209:2.3"] and "pāpo" in b["an4.207:2.3"]
assert "kalyāṇadhammo" in a["an4.209:4.3"] and "kalyāṇo" in b["an4.207:4.3"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("R114: three exact clauses, explicit comma and label difference.")
