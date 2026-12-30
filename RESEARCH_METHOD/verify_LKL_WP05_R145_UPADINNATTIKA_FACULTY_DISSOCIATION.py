#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R145_UPADINNATTIKA_FACULTY_DISSOCIATION.json").read_text(encoding="utf-8"))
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
x=sources["T5"]; c=p["comparison"]
def row(i): return x[f"patthana1.5:{i}.1"]
def headers(start,end,cond): return [row(i).split(" "+cond)[0] for i in range(start,end+1)]
def mapping(a,b): return [a.index(v)+1 if v in a else 0 for v in b]
a=headers(170,176,"hetupaccayena")
for key,start,cond in [("faculty_root_mapping",270,"indriyapaccayena"),("jhana_root_mapping",277,"jhānapaccayena"),("path_root_mapping",284,"maggapaccayena")]:
    assert mapping(a,headers(start,start+6,cond))==c[key]==list(range(1,8))
assert mapping(headers(205,207,"aññamaññapaccayena"),headers(291,293,"sampayuttapaccayena"))==c["association_mutual_mapping"]==[1,2,3]
assert mapping(headers(233,241,"pacchājātapaccayena"),headers(294,303,"vippayuttapaccayena"))==c["dissociation_post_mapping"]==[1,2,0,3,4,5,6,7,8,9]
assert c["novel_dissociation_header"]==296
tags=[[i,re.findall(r"<b>([^<]+)</b>",row(i))] for i in range(294,304)]
assert tags==c["dissociation_tags"]
for k,v in [("all",["Sahajātā","Purejātaṁ","Pacchājātā"]),("pre_only",["Purejātaṁ"]),("post_only",["Pacchājātā"]),("co_post",["Sahajātā","Pacchājātā"])]:
    assert [i for i,t in tags if t==v]==c["groups"][k]
assert all(c[k] is None for k in ("measured_physiology","empirical_causality","full_expansion_proven"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R145: faculty/jhana/path signatures and ten dissociation subtype frames.")
