#!/usr/bin/env python3
"""Compare co-arising mutual support local categories and lexical exceptions."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R61_COARISING_MUTUAL_SUPPORT_SCOPE.json").read_text(encoding="utf-8"))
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
def code(s): return "".join("A" if x.lower().startswith("aku") else "U" if x.lower().startswith("aby") else "K" for x in s.split() if x!="ca")
sets=[]
for r in p["grids"]:
    relation=r["relation"]; pairs=[]
    pattern=rf"((?:akusalo|kusalo|abyākato)(?: ca (?:akusalo|kusalo|abyākato))*(?: ca)?) dhamm(?:o|ā) ((?:akusalassa|kusalassa|abyākatassa)(?: ca (?:akusalassa|kusalassa|abyākatassa))*(?: ca)?) dhammassa {relation}paccayena"
    for i in range(r["start"],r["end"]+1):
        m=re.match(pattern,b[f"patthana1.2:{i}.1"],flags=re.I); assert m,i
        pairs.append(code(m[1])+":"+code(m[2]))
    assert pairs==r["pairs"],relation
    sets.append(set(pairs))
assert list(map(len,sets))==[9,3,13] and sets[1]<sets[0]<sets[2] and sets[2]-sets[0]=={"U:K","U:A","KU:K","AU:A"}
for x,y in p["parallel_pairs"]: assert b[f"patthana1.2:{x}.1"].replace("sahajātapaccayena","nissayapaccayena")==b[f"patthana1.2:{y}.1"]
for x,y in p["mutual_parallel_pairs"]: assert b[f"patthana1.2:{x}.1"].replace("sahajātapaccayena","aññamaññapaccayena")==b[f"patthana1.2:{y}.1"]
assert b["patthana1.2:756.1"].replace("sahajātapaccayena","nissayapaccayena")!=b["patthana1.2:768.1"]
assert b["patthana1.2:756.1"].replace("sahajātapaccayena","aññamaññapaccayena")!=b["patthana1.2:761.1"]
for r in p["u_variant_counts"]:
    raw=b[f"patthana1.2:{r['segment']}.1"]; assert raw.count(r["label"])==r["occurrences"] and raw.count("…")==r["ellipsis"]
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R61: three sets 9/3/13, eight and two parallel rows; U context exception 29/14/20 label counts, 12 anchors.")
