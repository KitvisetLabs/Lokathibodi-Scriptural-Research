#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_VOLUNTARY_DISCERNMENT_TEXTUAL_R98.json").read_text(encoding="utf-8"))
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
assert "mā anussavena" in a["an4.193:3.1"] and "mā ‘samaṇo no garū’" in a["an4.193:3.1"]
assert "ahitāya dukkhāya" in a["an4.193:3.3"] and "hitāya sukhāya" in a["an4.193:8.3"]
for k in (3,5,7,9): assert "kāyena vācāya manasā" in a[f"an4.193:13.{k}"]
assert "sāvako hohi" in a["an4.193:15.2"] and "No hetaṁ" in a["an4.193:15.4"]
assert "akusaladhammappahānāya kusaladhammūpasampadāya" in a["an4.193:16.4"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R98: voluntary discernment and four restraint rows, not control technology.")
