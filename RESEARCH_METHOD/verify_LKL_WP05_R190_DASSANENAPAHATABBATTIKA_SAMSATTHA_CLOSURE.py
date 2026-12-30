#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R190_DASSANENAPAHATABBATTIKA_SAMSATTHA_CLOSURE.json").read_text(encoding="utf-8"))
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
x=sources["T9"]; m=p["comparison"]
def row(i): return x[f"patthana1.9:{i}.1"]
nums={"ekaṁ":1,"dve":2,"tīṇi":3,"pañca":5,"cha":6,"satta":7,"nava":9,"sattarasa":17}
def parse(i,skip=0):
    z=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(i).split(" (")[0]).split()[skip:]:
        if w in nums: z.extend([[k,nums[w]] for k in pending]); pending=[]
        else: pending.append(w)
    assert not pending
    return z
a=parse(138); b=parse(144); c=parse(146,1); d=parse(148,1); e=parse(66,1); f=parse(131,1); g=parse(96)
assert [a,b,c,d,e,f,g]==[m[k] for k in ("positive","negative","mixed_positive_root","mixed_negative_root","prior_paticca_reverse","prior_paccaya_reverse","prior_paccaya_positive")]
assert len(a)==m["positive_count"]==23 and sum(v==3 for _,v in a)==22 and dict(a)["vipāke"]==1 and [k for k,_ in a]==[k for k,_ in g]
assert sum(v!=w for (_,v),(_,w) in zip(a,g))==m["positive_changed"]==22
assert len(b)==m["negative_count"]==10 and sum(v==3 for _,v in b)==8 and sum(v==1 for _,v in b)==2
assert [r for r in parse(127) if r[0] not in dict(b)]==m["negative_missing_from_prior"] and len(m["negative_missing_from_prior"])==10
assert len(c)==m["mixed_positive_root_count"]==7 and all(dict(b)[k]==v for k,v in c)
assert len(d)==m["mixed_negative_root_count"]==21 and d==e and m["reverse_equal_paticca"] and sum(v!=w for (_,v),(_,w) in zip(d,f))==m["reverse_changed"]==20
assert sum(v==3 for _,v in d)==19 and dict(d)["vipāke"]==1 and dict(d)["magge"]==2
assert all("saṁsaṭṭho" in row(i) for i in (134,135,136,140,141,142)) and "Sabbāni padāni vitthāretabbāni tīṇi" in row(137)
assert x["patthana1.9:149.2"].strip()=="Saṁsaṭṭhavāro." and "Sampayuttavāro saṁsaṭṭhavārasadiso" in row(150)
assert m["formal_complement_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R190: Saṁsaṭṭha 23/10/7/21 counts, reverse exact prior Paṭicca vector, explicit closure.")
