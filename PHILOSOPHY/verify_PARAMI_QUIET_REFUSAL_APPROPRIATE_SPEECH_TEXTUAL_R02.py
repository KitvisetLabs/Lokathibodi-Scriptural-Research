#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_QUIET_REFUSAL_APPROPRIATE_SPEECH_TEXTUAL_R02.json").read_text(encoding="utf-8"))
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

m,a,s=[json.loads(read(z["url"],z["blob"])) for z in p["source"]]
for i in p["not_spoken"]:
    assert "anatthasaṁhitaṁ" in m[f"mn58:8.{i}"] and "na bhāsati" in m[f"mn58:8.{i}"] or "anatthasaṁhitaṁ" in m[f"mn58:8.{i}"] and "na taṁ tathāgato" in m[f"mn58:8.{i}"]
for i in p["appropriate"]:
    z=m[f"mn58:8.{i}"];assert "bhūtaṁ tacchaṁ atthasaṁhitaṁ" in z and "kālaññū" in z
assert all(z in a["an5.198:1.3"] for z in p["an5_factors"])
assert "nappaṭiggaṇhāma" in s["sn7.2:2.9"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI TEXT R02: six source cases, five speech factors; no compulsory silence.")
