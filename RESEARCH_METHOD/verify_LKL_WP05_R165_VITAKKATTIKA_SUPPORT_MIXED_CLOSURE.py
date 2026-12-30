#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R165_VITAKKATTIKA_SUPPORT_MIXED_CLOSURE.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
x=sources["T7"]; m=p["comparison"]
ids={"savitakkasavicār":"A","avitakkavicāramatt":"B","avitakkaavicār":"C"}
def row(i): return x[f"patthana1.7:{i}.1"]
def tokens(s): return "".join(ids[k] for k in re.findall(r"savitakkasavicār|avitakkavicāramatt|avitakkaavicār",s.lower()))
words={"tettiṁsa":33,"cuddasa":14,"bāvīsa":22,"cha":6,"pañca":5,"tīṇi":3,"terasa":13,"ekādasa":11,"satta":7,"ekaṁ":1}
def groups(i):
    s=row(i).strip().replace("Nahetupaccayā ","").replace("…pe…",",").split(" (")[0].rstrip(".")
    return [[z.split()[:-1],words[z.split()[-1]]] for z in s.split(",") if z.strip()]
a=groups(197); b=groups(246)
assert a==m["paṭicca_inverse"] and b==m["support_inverse"] and len(b)==11
am={k:v for ks,v in a for k in ks}; bm=[[k,v] for ks,v in b for k in ks]
assert len(bm)==19 and sum(k in am for k,v in bm)==m["common_count"]==15
assert [[k,am[k],v] for k,v in bm if k in am and am[k]!=v]==m["changes"]==[["purejāte",6,14],["āsevane",5,13],["magge",3,5]]
assert [[k,v] for k,v in bm if k not in am]==m["support_only"]==[["vipāke",33],["āhāre",33],["indriye",33],["atthiyā",33]]
sa=[]
for i in range(249,260):
    s=row(i).split(" saṁsaṭṭho ",1)
    sa.append([i,tokens(s[0])+">"+tokens(re.split(r" dhammo | dhammā ",s[1])[0])])
assert sa==m["saṁsaṭṭha_heads"] and len({z[1] for z in sa})==11
z=row(261).strip().rstrip(".").split(", "); labs=["Hetuyā"]+z[1].split()[:-2]
assert labs==m["saṁsaṭṭha_positive_labels"] and len(labs)==23 and "pacchājāte" not in labs and z[0]=="Hetuyā ekādasa" and z[1].endswith("sabbattha ekādasa")
assert groups(264)==m["saṁsaṭṭha_negative"] and len(groups(264))==10
assert x["patthana1.7:247.2"].strip()=="Paccayavāro."
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R165: inverse support grouped count differences and association opening.")
