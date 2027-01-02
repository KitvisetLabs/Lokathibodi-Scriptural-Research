#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_KNOWLEDGE_CONDUCT_TEXTUAL_R80.json").read_text(encoding="utf-8"))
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
for i,t in ((2,"vijjāyantakaro"),(4,"caraṇenantakaro"),(6,"vijjācaraṇenantakaro"),(8,"aññatra vijjācaraṇenantakaro")):
    assert t in a[f"an4.175:{i}.1"] and "No hidaṁ" in a[f"an4.175:{i+1}.1"]
assert "yathābhūtaṁ na jānāti na passati" in a["an4.175:11.6"]
assert "yathābhūtaṁ jānāti passati" in a["an4.175:11.7"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R80: doctrinal knowledge/conduct and epistemic scope.")
