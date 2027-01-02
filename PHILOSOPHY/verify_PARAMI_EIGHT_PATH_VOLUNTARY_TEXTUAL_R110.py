#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_EIGHT_PATH_VOLUNTARY_TEXTUAL_R110.json").read_text(encoding="utf-8"))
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
assert a["an4.205:2.2"].count(" hoti")==a["an4.205:4.2"].count(" hoti")==p["domains"]==8
assert a["an4.205:2.2"].replace("micchā","sammā")==a["an4.205:4.2"]
for i in range(2,10):
    assert a[f"an4.205:3.{i}"].replace("micchā","sammā").replace("Idha bhikkhave","Idha, bhikkhave")==a[f"an4.205:5.{i}"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("R110: eight matched path categories; exact joined spelling.")
