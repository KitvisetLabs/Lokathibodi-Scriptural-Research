#!/usr/bin/env python3
"""Check Vb18 complete summary count forms and arising-time distinctions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R48_REALM_CONTEXT_MATRIX.json").read_text(encoding="utf-8"))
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
assert len(sources)==1 and len(p["pinned_rows"])==25
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
d=sources["V"]; matrix=p["matrix"]
assert len(matrix)==5 and all(d[r["segment"]].strip().rstrip(".").split(", ")==r["phrases"] and len(r["counts"])==12 for r in matrix)
assert matrix[3]["counts"][:3]==matrix[4]["counts"][:3]==[4,2,2]
assert [i for i,(x,y) in enumerate(zip(matrix[3]["counts"],matrix[4]["counts"])) if x!=y]==[3,4,5]
assert [r["counts"][4] for r in matrix]==[22,22,14,11,12]
assert len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R48: five 12-position summary vectors, 25 exact clauses, three differences in same first-three pattern, arising-time exceptions, seven anchors.")
