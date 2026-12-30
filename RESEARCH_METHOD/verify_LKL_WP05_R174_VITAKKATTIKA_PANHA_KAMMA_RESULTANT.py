#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R174_VITAKKATTIKA_PANHA_KAMMA_RESULTANT.json").read_text(encoding="utf-8"))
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
        s=re.split(r" dhammo | dhammā ",row(i),maxsplit=1)
        assert condition in s[1]
        z.append([i,tokens(s[0])+">"+tokens(s[1].split(condition)[0])])
    return z
a=heads(483,493,"kammapaccayena"); b=heads(271,281,"hetupaccayena")
assert a==m["kamma"] and b==m["root"] and len({z[1] for z in a})==11 and [z[1] for z in a]==[z[1] for z in b]
tags=[[i,re.findall(r"<b>(.*?)</b>",row(i))] for i,_ in a]
prefix=[[i,"sahajātā, nānākkhaṇikā" in row(i).split("<b>")[0]] for i,_ in a]
assert tags==m["tags"] and all(v==["Sahajātā","Nānākkhaṇikā"] for _,v in tags) and prefix==m["prefix"] and all(v for _,v in prefix)
r=[i for i in range(494,508) if "vipākapaccayena paccayo" in row(i) and re.search(r" dhammo | dhammā ",row(i))]
assert r==m["resultant_displayed_heads"] and len(r)==12
assert "sattapi pañhā paripuṇṇā" in row(496) and "pañca pañhā kātabbā" in row(498)
assert m["resultant_group_counts"]==[7,5] and sum(m["resultant_group_counts"])+m["resultant_remaining_heads"]==m["resultant_conditional_count"]==21
assert m["resultant_conditional_count"]-len(r)==m["resultant_not_independently_displayed"]==9
assert x["patthana1.7:508.0"].strip()=="Āhāra"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R174: 11 ordered kamma heads and dual tags; resultant 12 displayed conditional 21.")
