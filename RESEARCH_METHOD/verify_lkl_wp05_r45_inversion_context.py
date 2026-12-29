#!/usr/bin/env python3
"""Check primary paired inversion classes and separate attention context."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R45_INVERSION_CONTEXT.json").read_text(encoding="utf-8"))
def read(url,blob):
    url=url.replace("https://github.com/","https://raw.githubusercontent.com/").replace("/blob/","/")
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob,url
    return raw.decode("utf-8")
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
assert len(sources)==2 and len(p["pinned_rows"])==15
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
a=sources["T1"]; b=sources["T2"]
terms=["saññāvipallāso","cittavipallāso","diṭṭhivipallāso"]
assert sum(all(t in a[f"an4.49:1.{n}"] for t in terms) for n in range(3,7))==4
assert sum(all("na"+t in a[f"an4.49:2.{n}"] for t in terms) for n in range(3,7))==4
assert all(b["vb17:224.2"].count(x)==4 for x in ("saññāvipariyāso","cittavipariyāso","diṭṭhivipariyāso"))
assert b["vb17:208.2"].count("ayoniso manasikāro")==4
assert p["matrix"]["objects"]*p["matrix"]["dimensions"]==p["matrix"]["negative_patterns"]==p["matrix"]["paired_noninversions"]==12
assert len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R45: two pinned texts, 15 clauses, four-by-three paired classifications, separate attention context, seven corpus anchors.")
