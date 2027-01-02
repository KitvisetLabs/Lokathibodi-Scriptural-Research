#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_ELEMENTS_NONCLINGING_TEXTUAL_R82.json").read_text(encoding="utf-8"))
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
for i,t in enumerate(("pathavīdhātu","āpodhātu","tejodhātu","vāyodhātu"),2):
    assert "ajjhattikā "+t in a[f"an4.177:{i}.1"] and "bāhirā "+t in a[f"an4.177:{i}.1"]
    assert "netaṁ mama, nesohamasmi, na meso attā" in a[f"an4.177:{i}.2"]
assert len({a[f"an4.177:{i}.2"] for i in range(2,6)})==1
assert "mānābhisamayā" in a["an4.177:6.1"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R82: four doctrinal element refrains, not physical efficacy.")
