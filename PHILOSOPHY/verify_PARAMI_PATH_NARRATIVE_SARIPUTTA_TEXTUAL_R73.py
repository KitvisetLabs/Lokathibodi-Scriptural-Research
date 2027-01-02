#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_PATH_NARRATIVE_SARIPUTTA_TEXTUAL_R73.json").read_text(encoding="utf-8"))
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
assert "mahāmoggallāno yenāyasmā sāriputto" in a["an4.168:1.1"]
assert "katamaṁ te paṭipadaṁ" in a["an4.168:2.8"]
assert "sukhā khippābhiññā" in a["an4.168:3.5"] and "dukkhā khippābhiññā" not in a["an4.168:3.5"]
assert all("anupādāya āsavehi cittaṁ vimuttan" in a["an4.168:"+i] for i in ("2.8","3.5"))
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R73: distinct doctrinal path narrative, no actual rank.")
