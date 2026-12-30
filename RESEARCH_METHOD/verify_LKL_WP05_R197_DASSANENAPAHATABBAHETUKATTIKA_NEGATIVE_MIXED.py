#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R197_DASSANENAPAHATABBAHETUKATTIKA_NEGATIVE_MIXED.json").read_text(encoding="utf-8"))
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
m=p["comparison"]; x=sources["T10"]
def row(i): return x[f"patthana1.10:{i}.1"]
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def head(s): return ">".join(tok(v) for v in re.split(" uppajjati | uppajjanti ",s)[0].split(" paṭicca "))
def rows(a,b): return [[i,head(row(i))] for i in range(a,b+1)]
assert [rows(a,b) for a,b in ((45,47),(48,52),(54,63),(65,71),(74,82))]==[m[k] for k in ("negative_root","negative_object","negative_prenascence_visible","negative_kamma","negative_dissociation_visible")]
assert [len(m[k]) for k in ("negative_root","negative_object","negative_prenascence_visible","negative_kamma","negative_dissociation_visible")]==[3,5,10,7,9]
nums={"tīṇi":3,"pañca":5,"sattarasa":17,"terasa":13,"satta":7,"ekaṁ":1,"ekādasa":11,"dve":2}
def parse(i,k=0):
    w=re.sub(r"[,\.]","",row(i).split(" (")[0]).split()[k:]; return [[w[j],nums[w[j+1]]] for j in range(0,len(w),2)]
a,b,c=parse(83),parse(85,1),parse(87,1)
assert [a,b,c]==[m[k] for k in ("negative","mixed_positive_root","mixed_negative_root")] and [len(a),len(b),len(c)]==[20,15,21]
assert [r for r in a if r[0] not in dict(b)]==m["removed"] and len(m["removed"])==5 and all(r in a for r in b) and m["unchanged"]
assert sum(v==3 for _,v in c)==19 and dict(c)["vipāke"]==1 and dict(c)["magge"]==2 and dict(a)["napurejāte"]==13 and dict(a)["navippayutte"]==11
assert dict(a)["naanantare"]==dict(a)["nasamanantare"]==dict(b)["naanantare"]==dict(b)["nasamanantare"]==5 and dict(c)["anantare"]==dict(c)["samanantare"]==3
assert m["empirical_causality"] is None and m["formal_complement_proven"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R197: negative20/mixed15/21, exact removed five, immediate condition5 vs3")
