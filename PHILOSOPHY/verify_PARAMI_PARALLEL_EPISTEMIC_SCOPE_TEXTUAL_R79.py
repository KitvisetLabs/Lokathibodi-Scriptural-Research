#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("PARAMI_PARALLEL_EPISTEMIC_SCOPE_TEXTUAL_R79.json").read_text(encoding="utf-8"))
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
for row in [f"{i}.1" for i in range(2,10)]+[f"11.{i}" for i in range(1,8)]:
    x,y=a["an4.174:"+row],b["an4.173:"+row]
    if row=="11.5":
        assert x!=y and x.endswith(". ") and y.endswith("; ") and x[:-2]==y[:-2]
    elif row=="11.6":
        assert x!=y and x.startswith("Y") and y.startswith("y") and x[1:]==y[1:]
    else:
        assert x==y,row
assert a["an4.174:1.1"]!=b["an4.173:1.1"]
assert "an4.174:10.9" in a and "an4.173:10.9" not in b
assert p["empirical_scm"] is p["automatic_rank"] is p["retaliation_claim"] is None
print("PARAMI R79: 13 exact parallel rows and two explicit punctuation/case variants, not independent empirical evidence.")
