#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_AFFECTION_NONRETALIATION_TEXTUAL_R105.json").read_text(encoding="utf-8"))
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
for g,(prior,act,out) in enumerate(p["matrix"],2):
    assert (" iṭṭho " if prior=="affection" else " aniṭṭho ") in a[f"an4.200:{g}.2"]
    assert (" iṭṭhena " if act=="kind" else " aniṭṭhena ") in a[f"an4.200:{g}.3"]
    assert ("pemaṁ janeti" if out=="affection" else "dosaṁ janeti") in a[f"an4.200:{g}.6"]
assert a["an4.200:11.2"].replace("paccakkosati","na paccakkosati").replace("paṭirosati","na paṭirosati").replace("paṭibhaṇḍati","na paṭibhaṇḍati")==a["an4.200:12.2"]
assert a["an4.200:17.2"].replace("pahīno na hoti","pahīno hoti")==a["an4.200:18.2"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("R105: four relation examples, nonretaliation and conceit textual contrasts.")
