#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_BODY_SPEECH_MIND_TEXTUAL_R40.json").read_text(encoding="utf-8"))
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
for r in ("2.2","5.2"):
    assert all(k in a["an4.135:"+r] for k in ("kāyakammena","vacīkammena","manokammena"))
assert a["an4.135:2.2"].count("sāvajjena")==a["an4.135:5.2"].count("anavajjena")==3
for i in range(2,5):
    assert "sāvajjena bahulaṁ" in a[f"an4.135:3.{i}"] and "appaṁ anavajjena" in a[f"an4.135:3.{i}"]
    assert "anavajjena bahulaṁ" in a[f"an4.135:4.{i}"] and "appaṁ sāvajjena" in a[f"an4.135:4.{i}"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI TEXT R40: four textual conduct categories across action domains, no rank.")
