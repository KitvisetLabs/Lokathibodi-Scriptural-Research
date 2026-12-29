#!/usr/bin/env python3
"""Check predominance mode subdivision and scoped category differences."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R59_PREDOMINANCE_SUBMODE_GRID.json").read_text(encoding="utf-8"))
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
import re
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in b[r["segment"]] for v in r["tokens"]),r["segment"]
def code(x): return "A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K"
for r in p["rows"]:
    raw=b[r["segment"]]
    m=re.match(r"(akusalo|kusalo|abyākato) dhammo ((?:akusalassa|kusalassa|abyākatassa)(?: ca (?:akusalassa|kusalassa|abyākatassa))*(?: ca)?) dhammassa adhipati ?paccayena paccayo",raw,flags=re.I)
    assert m,r["segment"]
    target="".join(code(x) for x in m[2].split() if x!="ca")
    assert code(m[1])+(target if len(target)==1 else "("+target+")")==r["pair"]
    assert [x for x in ["Ārammaṇādhipati","Sahajātādhipati"] if "<b>"+x+"</b>" in raw]==r["modes"]
o={r["pair"] for r in p["rows"] if "Ārammaṇādhipati" in r["modes"]}; s={r["pair"] for r in p["rows"] if "Sahajātādhipati" in r["modes"]}
assert (len(o|s),len(o),len(s),len(o&s),len(o-s),len(s-o))==(10,7,7,4,3,3)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
r=next(x for x in p["maps"] if x["id"]=="B23"); prior=json.loads(read(r["url"],r["blob"])); old={x["pair"] for x in prior["grid"]}
assert old-(o|s)=={"AK"} and (o|s)-old=={"K(KU)","A(AU)"}
assert [b["patthana1.2:727.1"].count(w) for w in prior["lexical_terms"]]==[3,3,0,0,0]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R59: ten pairs, mode sets 7/7 overlap4, one prior pair absent two mixed added; exact primary and 12 anchors.")
