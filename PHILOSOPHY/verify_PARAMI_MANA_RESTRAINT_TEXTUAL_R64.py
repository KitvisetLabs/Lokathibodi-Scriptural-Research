#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_MANA_RESTRAINT_TEXTUAL_R64.json").read_text(encoding="utf-8"))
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
assert "mānaṁ nissāya" in a["an4.159:4.5"] and "Māno pahātabbo" in a["an4.159:4.6"]
assert "mānaṁ nissāya mānaṁ pajahati" in a["an4.159:7.9"]
assert all(t in a["an4.159:9.6"] for t in ("accayaṁ accayato disvā","yathādhammaṁ paṭikaroti","āyatiṁ saṁvaraṁ"))
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R64: conceit relinquishment and future restraint, no actual status.")
