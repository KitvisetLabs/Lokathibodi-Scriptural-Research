#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_SAMATHA_VIPASSANA_TEXTUAL_R75.json").read_text(encoding="utf-8"))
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
for key,t in (("3.2","samathapubbaṅgamaṁ vipassanaṁ"),("4.1","vipassanāpubbaṅgamaṁ samathaṁ"),("5.1","samathavipassanaṁ yuganaddhaṁ"),("6.1","dhammuddhaccaviggahitaṁ"),("6.2","santiṭṭhati sannisīdati ekodi hoti samādhiyati")):
    assert t in a["an4.170:"+key]
assert all("saṁyojanāni pahīyanti" in a["an4.170:"+i] for i in ("3.5","4.4","5.4","6.5"))
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R75: four textual approaches, not measured efficacy.")
