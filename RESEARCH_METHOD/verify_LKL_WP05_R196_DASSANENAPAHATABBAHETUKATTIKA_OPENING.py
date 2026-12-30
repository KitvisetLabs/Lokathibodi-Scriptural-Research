#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R196_DASSANENAPAHATABBAHETUKATTIKA_OPENING.json").read_text(encoding="utf-8"))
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
m=p["comparison"]; x=sources["T10"]; y=sources["T9"]
def row(i): return x[f"patthana1.10:{i}.1"]
def tok(s):
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}; return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def head(s): return ">".join(tok(v) for v in re.split(" uppajjati | uppajjanti ",s)[0].split(" paṭicca "))
def rows(o,t,a,b): return [[i,head(o[f"patthana1.{t}:{i}.1"])] for i in range(a,b+1)]
a=rows(x,10,1,17); b=rows(y,9,1,9); c=rows(x,10,18,26)
assert a==m["t10_root"] and b==m["t9_root"] and len(set(v for _,v in a))==17 and len(set(v for _,v in b))==9
assert [r for r in a if r[1] not in {v for _,v in b}]==m["extra"] and len(m["extra"])==8
assert c==m["t10_object_visible"] and len(c)==9 and "tīṇi" in row(21) and m["object_abbreviated_row"]==21 and len(c)+2==m["object_source_count"]==11
assert rows(x,10,27,31)==m["predominance_visible"] and "adhipatiyā moho natthi" in row(28) and m["predominance_source_count"]==9
nums={"sattarasa":17,"ekādasa":11,"nava":9,"ekaṁ":1}; w=re.sub(r"[,\.]","",row(43).split(" (")[0]).split(); z=[[w[i],nums[w[i+1]]] for i in range(0,len(w),2)]
assert z==m["summary"] and len(z)==23 and dict(z)["Hetuyā"]==17 and dict(z)["ārammaṇe"]==11 and dict(z)["adhipatiyā"]==9 and dict(z)["vipāke"]==1 and "pacchājāte" not in dict(z)
assert m["empirical_causality"] is None and m["original_reading"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R196: T10 root17 vs T9 nine; eight new visible heads; object9/11, summary23")
