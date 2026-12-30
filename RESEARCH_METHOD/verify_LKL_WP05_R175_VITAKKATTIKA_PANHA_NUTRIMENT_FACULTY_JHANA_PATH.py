#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R175_VITAKKATTIKA_PANHA_NUTRIMENT_FACULTY_JHANA_PATH.json").read_text(encoding="utf-8"))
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
def heads(a,b,condition):
    z=[]
    for i in range(a,b+1):
        if condition not in row(i) or not re.search(r" dhammo | dhammā ",row(i)): continue
        s=re.split(r" dhammo | dhammā ",row(i),maxsplit=1)
        z.append([i,tokens(s[0])+">"+tokens(s[1].split(condition)[0])])
    return z
a=heads(508,514,"āhārapaccayena"); b=heads(515,521,"indriyapaccayena")
c=heads(522,534,"jhānapaccayena"); d=heads(535,542,"maggapaccayena")
assert a==m["nutriment"] and b==m["faculty"] and c==m["jhana"] and d==m["path"]
assert [z[1] for z in a]==[z[1] for z in b] and len(a)==len(b)==6
assert all("satta pañhā" in row(i) and "vibhajitabbā" in row(i) for i in (510,517,523,536))
assert all("pañca pañhā" in row(i) and "vibhajitabbā" in row(i) for i in (525,538))
assert m["grouped_nutriment"]==m["grouped_faculty"]==[7] and m["grouped_jhana"]==m["grouped_path"]==[7,5]
assert [len(a)-2+7,len(b)-2+7,len(c)-2+7+5,len(d)-2+7+5]==m["conditional_counts"]==[11,11,21,16]
cc={z[1] for z in c}; dd={z[1] for z in d}
assert len(cc)==11 and len(dd)==6 and dd<cc
assert [z[1] for z in c if z[1] not in dd]==m["jhana_only"]==["C>B","C>BC","BC>B","BC>C","BC>BC"]
assert x["patthana1.7:543.0"].strip()=="Sampayutta"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R175: nutrient/faculty six each; jhana/path 11/6 displayed, grouped 21/16.")
