#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_ANALOGY_SCOPE_TEXTUAL_R83.json").read_text(encoding="utf-8"))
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
for key in ("1.5","3.3"):
    assert "na pakkhandati nappasīdati na santiṭṭhati nādhimuccati" in a["an4.178:"+key]
for key in ("2.3","4.3"):
    assert "pakkhandati pasīdati santiṭṭhati adhimuccati" in a["an4.178:"+key]
assert "lep agatena".replace(" ","") in a["an4.178:1.7"] and "suddhena hatthena" in a["an4.178:2.5"]
assert "āyamukhāni tāni pidaheyya" in a["an4.178:3.6"] and "āyamukhāni tāni vivareyya" in a["an4.178:4.6"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R83: doctrinal contrast and analogy, not physical evidence.")
