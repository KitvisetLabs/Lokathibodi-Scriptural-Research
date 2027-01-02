#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_DOCTRINAL_TIME_SCOPE_TEXTUAL_R74.json").read_text(encoding="utf-8"))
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
for key,x,y in (("1.3","diṭṭheva dhamme","sasaṅkhāraparinibbāyī"),("1.4","kāyassa bhedā","sasaṅkhāraparinibbāyī"),("1.5","diṭṭheva dhamme","asaṅkhāraparinibbāyī"),("1.6","kāyassa bhedā","asaṅkhāraparinibbāyī")):
    assert x+" "+y in a["an4.169:"+key]
for key,t in (("2.8","adhimattattā"),("3.8","muduttā"),("4.7","adhimattattā"),("5.6","muduttā")):
    assert t in a["an4.169:"+key]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R74: doctrinal distinctions only.")
