#!/usr/bin/env python3
"""Check pinned relation-specific definitions and exclusions and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R25_RELATIONAL_DEFINITION.json").read_text(encoding="utf-8"))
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
s=json.loads(read(p["primary"]["url"],p["primary"]["blob"]))
assert len(p["pinned_rows"])==20 and sum(len(r["tokens"]) for r in p["pinned_rows"])==57
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
a=[s[k].strip() for k in p["groups"]]; b=[s[k].strip() for k in p["exclusions"]]
assert len(a)==len(b)==4 and len(set(a))==len(set(b))==1 and a[0]!=b[0]
assert "viññāṇakkhandho" not in a[0] and "viññāṇakkhandho" in b[0]
assert "Ṭhapetvā phassaṁ" in b[0] and "Ṭhapetvā upādānaṁ" in s["vb6:59.2"]
assert s[p["equal_definition"][0]]==s[p["equal_definition"][1]]
for x,y in (("vb6:17.2","vb6:60.2"),("vb6:18.4","vb6:61.4"),("vb6:19.2","vb6:61.7")):
    assert "sattānaṁ" in s[x] and "dhammānaṁ" in s[y]
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==8
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R25: 57 terms, four replicated three-aggregate definitions and four exclusions, identical pair and three context contrasts, eight source anchors, 12 lanes.")
