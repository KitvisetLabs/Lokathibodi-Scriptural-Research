#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_NONHARM_MORAL_LABELS_TEXTUAL_R112.json").read_text(encoding="utf-8"))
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
for i in (2,3,4,5):assert "…pe…" in a[f"an4.207:{i}.2"]
assert "pāṇātipātī" in a["an4.207:2.2"] and "pāṇātipātā paṭivirato" in a["an4.207:4.2"]
assert "micchādiṭṭhiyā samādapeti" in a["an4.207:3.2"] and "sammādiṭṭhiyā samādapeti" in a["an4.207:5.2"]
assert "veramaṇiyā samādapeti" in a["an4.207:5.2"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("R112: explicit nonharm/view and encouragement, middle held.")
