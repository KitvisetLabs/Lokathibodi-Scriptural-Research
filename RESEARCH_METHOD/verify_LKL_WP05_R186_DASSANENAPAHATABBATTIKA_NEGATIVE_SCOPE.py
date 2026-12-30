#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R186_DASSANENAPAHATABBATTIKA_NEGATIVE_SCOPE.json").read_text(encoding="utf-8"))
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
nums={"ekaṁ":1,"dve":2,"tīṇi":3,"pañca":5,"satta":7,"nava":9}
def parse(i,skip=0):
    z=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(i)).split()[skip:]:
        if w in nums: z.extend([[k,nums[w]] for k in pending]); pending=[]
        else: pending.append(w)
    assert not pending
    return z
n=parse(62); a=parse(64,1); b=parse(66,1)
assert n==m["negative"] and a==m["mixed_positive_root"] and b==m["mixed_negative_root"]
assert len(n)==m["negative_count"]==20 and len(a)==m["mixed_positive_root_count"]==15 and len(b)==m["mixed_negative_root_count"]==21
assert [r for r in n if r[0] not in dict(a)]==m["negative_removed_in_mixed"] and len(m["negative_removed_in_mixed"])==5
assert sum(dict(n)[k]!=v for k,v in a)==m["shared_count_changes"]==0
assert [sum(v==i for _,v in n) for i in (1,3,5,7,9)]==[4,3,8,1,4]
assert [sum(v==i for _,v in b) for i in (1,2,3)]==[1,1,19]
assert dict(b)["vipāke"]==1 and dict(b)["magge"]==2
pr=list(range(41,48)); assert pr==m["prenascence_visible_rows"] and [i for i in pr if "napurejātapaccayā" in row(i)]==m["prenascence_explicit_condition_rows"] and [i for i in pr if "napurejātapaccayā" not in row(i)]==m["prenascence_abbreviated_rows"]
assert all("…pe…" in row(i) for i in m["prenascence_abbreviated_rows"])
assert x["patthana1.9:67.3"].strip()=="Paṭiccavāro." and "paṭiccavārasadiso" in row(69)
assert m["formal_complement_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R186: T9 20 pure negative, 15 unchanged shared mixed labels, 21 reverse mixed; explicit closure.")
