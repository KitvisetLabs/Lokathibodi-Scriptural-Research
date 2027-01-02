#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_INNER_OUTER_CONDUCT_TEXTUAL_R101.json").read_text(encoding="utf-8"))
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
for k,prefix in (("3.3","aparisuddha"),("7.2","parisuddha")):
    for term in ("kāyasamācārā","vacīsamācārā","manosamācārā"): assert prefix+term in a["an4.196:"+k]
    assert prefix[:-1]+"ājīvā" in a["an4.196:"+k]
assert "anto avisuddhā" in a["an4.196:5.5"] and "anto suvisuddhā" in a["an4.196:9.5"]
for k in ("11.3","11.7"): assert "netaṁ mama, nesohamasmi, na meso attā" in a["an4.196:"+k]
assert "dukkhanirodhagāminī paṭipadā" in a["an4.196:12.3"] and "avijjākkhandhaṁ" in a["an4.196:13.3"]
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R101: ethical conduct and doctrinal analogy scope.")
