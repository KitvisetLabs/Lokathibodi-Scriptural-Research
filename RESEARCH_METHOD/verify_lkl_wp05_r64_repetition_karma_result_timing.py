#!/usr/bin/env python3
"""Verify local repetition karma result case and temporal mode distinctions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R64_REPETITION_KARMA_RESULT_TIMING.json").read_text(encoding="utf-8"))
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
a=sources["T1"]; b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def code(s): return "".join("A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K" for x in s.split() if x!="ca")
sets=[]
for r in p["grids"]:
    relation=r["relation"]; pairs=[]
    pattern=rf"(akusalo|kusalo|abyākato) dhammo ((?:akusalassa|kusalassa|abyākatassa)(?: ca (?:akusalassa|kusalassa|abyākatassa))*(?: ca)?) dhammassa {relation}paccayena"
    for i in range(r["start"],r["end"]+1):
        m=re.match(pattern,b[f"patthana1.2:{i}.1"],flags=re.I); assert m,i; pairs.append(code(m[1])+":"+code(m[2]))
    assert pairs==r["pairs"]; sets.append(set(pairs))
assert list(map(len,sets))==[3,7,1] and sets[2]<sets[0]<sets[1]
for x,y in [(736,821),(738,822)]: assert b[f"patthana1.2:{x}.1"].replace("anantarapaccayena","āsevanapaccayena")==b[f"patthana1.2:{y}.1"]
assert "vipākābyākatā" in b["patthana1.2:740.1"] and "vipākābyākatā" not in b["patthana1.2:823.1"]
assert b["patthana1.2:825.1"].replace("Kusalo","Akusalo").replace("kusalā cetanā","akusalā cetanā")==b["patthana1.2:828.1"]
assert [i for i in range(824,831) if "<b>Nānākkhaṇikā</b>" in b[f"patthana1.2:{i}.1"]]==[825,828]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R64: three sets 3/7/1, two repeated immediate parallels, functional-only exception and two explicit karma temporal splits, 12 anchors.")
