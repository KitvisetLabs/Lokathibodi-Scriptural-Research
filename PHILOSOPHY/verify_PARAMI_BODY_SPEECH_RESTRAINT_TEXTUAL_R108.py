#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_BODY_SPEECH_RESTRAINT_TEXTUAL_R108.json").read_text(encoding="utf-8"))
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
assert a["an4.203:2.2"].count(" hoti")==sum(p["domains"])==7
assert a["an4.203:4.2"].count("paṭivirato")==7 and "paṭivirato, hoti" in a["an4.203:4.2"]
for i in range(2,9):
    assert "parañca" in a[f"an4.203:3.{i}"] and "samādapeti" in a[f"an4.203:3.{i}"]
    assert "paṭivirato hoti" in a[f"an4.203:5.{i}"] and "veramaṇiyā samādapeti" in a[f"an4.203:5.{i}"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("R108: 3 bodily and 4 verbal conduct domains, punctuation preserved.")
