#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R195_DASSANENAPAHATABBATTIKA_INVERSE_CLOSURE.json").read_text(encoding="utf-8"))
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
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
inv=[]
for i in range(245,259):
    a,b=re.split(r" dhammo | dhammā ",row(i),maxsplit=1); h,c=b.split(" dhammassa",1); inv.append([i,tok(a)+">"+tok(h),[v.replace("paccayena paccayo","").strip() for v in re.split(r" … |, ",c.strip().replace(".",""))]])
assert inv==m["inverse"] and len({r[1] for r in inv})==m["inverse_count"]==14 and len(inv[7][2])==8
assert [len(r[2]) for r in inv[-4:]]==[2,4,2,4]
nums={"ekaṁ":1,"tīṇi":3,"pañca":5,"satta":7,"aṭṭha":8,"nava":9,"dasa":10,"dvādasa":12,"terasa":13,"cuddasa":14}
def parse(i,skip=0):
    z=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(i).split(" (")[0]).split()[skip:]:
        if w in nums: z.extend([[k,nums[w]] for k in pending]); pending=[]
        else: pending.append(w)
    assert not pending
    return z
a=parse(243); b=parse(259); c=parse(261,1); d=parse(263,1)
assert [a,b,c,d]==[m[k] for k in ("positive","negative","mixed_positive_root","mixed_negative_root")]
assert len(b)==m["negative_count"]==24 and [sum(v==i for _,v in b) for i in (8,10,12,14)]==[3,4,1,16]
assert len(c)==m["mixed_positive_root_count"]==19 and sum(v==7 for _,v in c)==16 and sum(v==3 for _,v in c)==3
assert len(d)==m["mixed_negative_root_count"]==23 and d==a[1:] and m["reverse_equal_positive_minus_root"]
assert row(265).strip()=="Dassanenapahātabbattikaṁ niṭṭhitaṁ." and m["formal_complement_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R195: inverse14, negative24, mixed19/23, exact T9 closure.")
