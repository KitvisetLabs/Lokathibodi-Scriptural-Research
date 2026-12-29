#!/usr/bin/env python3
"""Verify nutrient faculty path and jhana local grids and named-factor differences."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R65_NUTRIMENT_FACULTY_FACTOR_SCOPE.json").read_text(encoding="utf-8"))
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
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def code(s): return "".join("A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K" for x in s.split() if x!="ca")
for r in p["grids"]:
    relation=r["relation"]; pairs=[]
    pattern=rf"(akusalo|kusalo|abyākato) dhammo ((?:akusalassa|kusalassa|abyākatassa)(?: ca (?:akusalassa|kusalassa|abyākatassa))*(?: ca)?) dhammassa {relation}paccayena"
    for i in range(r["start"],r["end"]+1):
        m=re.match(pattern,b[f"patthana1.2:{i}.1"],flags=re.I); assert m,i; pairs.append(code(m[1])+":"+code(m[2]))
    assert pairs==r["pairs"]==p["grids"][0]["pairs"]
exact=0; spacing=0
for name,start,term in [("indriya",839,"kusalā indriyā"),("jhāna",846,"kusalāni jhānaṅgāni"),("magga",853,"kusalāni maggaṅgāni")]:
    for i in range(6):
        x=b[f"patthana1.2:{832+i}.1"].replace("āhārapaccayena",name+"paccayena").replace("kusalā āhārā",term); y=b[f"patthana1.2:{start+i}.1"]
        if x==y: exact+=1
        else: assert start+i==844 and x.replace("— ","—")==y.replace("— ","—"); spacing+=1
assert (exact,spacing)==(17,1)
assert b["patthana1.2:852.1"].replace("jhānapaccayena","maggapaccayena").replace("jhānaṅgāni","maggaṅgāni")==b["patthana1.2:859.1"]
assert "Kabaḷīkāro āhāro" in b["patthana1.2:838.1"] and "Kabaḷīkāro āhāro" not in b["patthana1.2:845.1"]
assert "Rūpajīvitindriyaṁ" in b["patthana1.2:845.1"] and "Rūpajīvitindriyaṁ" not in b["patthana1.2:852.1"]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R65: four seven-pair grids, 17 exact local parallels + one spacing difference, U-specific exceptions; 12 anchors.")
