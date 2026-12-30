#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R189_DASSANENAPAHATABBATTIKA_PACCAYA_NEGATIVE_CLOSURE.json").read_text(encoding="utf-8"))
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
a=parse(62); b=parse(127); c=parse(129,1); d=parse(131,1); e=parse(66,1)
assert [a,b,c,d,e]==[m[k] for k in ("prior_negative","negative","mixed_positive_root","mixed_negative_root","prior_reverse")]
assert [k for k,_ in a]==[k for k,_ in b] and [k for k,_ in d]==[k for k,_ in e]
changes=[[k,v,w] for (k,v),(_,w) in zip(a,b) if v!=w]; assert changes==m["negative_changed"] and len(changes)==6 and len(b)-len(changes)==m["negative_unchanged"]==14
assert len(b)==m["negative_count"]==20 and len(c)==m["mixed_positive_root_count"]==15 and all(dict(b)[k]==v for k,v in c)
rev=[[k,v,w] for (k,v),(_,w) in zip(e,d)]; assert rev==m["reverse_changes"] and len(d)==m["mixed_negative_root_count"]==21
assert sum((v,w)==(3,7) for _,v,w in rev)==19 and sum((v,w)==(2,6) for _,v,w in rev)==1 and sum(v==w for _,v,w in rev)==m["reverse_unchanged"]==1
assert sum("napurejātapaccayā" in row(i) for i in range(111,118))==m["prenascence_explicit"]==7
assert sum("nakammapaccayā" in row(i) for i in range(119,126))==m["kamma_visible"]==7 and [i for i in range(119,126) if "dhammaṁ …pe… nakammapaccayā" in row(i)]==m["kamma_abbreviated_outcome"]
assert x["patthana1.9:132.2"].strip()=="Paccayavāro." and "paccayasadiso kātabbo" in row(133)
assert m["formal_complement_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R189: 6/20 negative changes and 20/21 reverse-mixed changes, explicit Paccayavāra closure.")
