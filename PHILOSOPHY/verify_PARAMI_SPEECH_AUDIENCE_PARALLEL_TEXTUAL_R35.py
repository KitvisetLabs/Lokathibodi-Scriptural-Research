#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_SPEECH_AUDIENCE_PARALLEL_TEXTUAL_R35.json").read_text(encoding="utf-8"))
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
b=json.loads(read(p["source"][1]["url"],p["source"][1]["blob"]))
for r,x,y in (("1.5","khattiyaparisā","bhikkhuparisā"),("2.3","brāhmaṇaparisā","bhikkhuniparisā"),("3.3","gahapatiparisā","upāsakaparisā"),("4.3","samaṇaparisā","upāsikāparisā")):
    assert x in a["an4.130:"+r] and y in b["an4.129:"+r]
    assert "rājā cakkavattī tuṇhī bhavati" in a["an4.130:"+r] and "ānando tuṇhī bhavati" in b["an4.129:"+r]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI TEXT R35: four parallel formulas with distinct subjects, not accession causal evidence.")
