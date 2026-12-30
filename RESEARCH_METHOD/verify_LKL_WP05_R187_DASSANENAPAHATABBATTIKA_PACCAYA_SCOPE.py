#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R187_DASSANENAPAHATABBATTIKA_PACCAYA_SCOPE.json").read_text(encoding="utf-8"))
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
def sig(i):
    a,b=re.split(r" dhammaṁ (?:paṭicca|paccayā) ",row(i)); return tok(a)+">"+tok(re.split(r" dhammo uppajjati| dhammā uppajjanti| … tīṇi",b)[0])
for k,(a,b) in m["ranges"].items(): assert [[i,sig(i)] for i in range(a,b+1)]==m["groups"][k]
assert len(m["groups"]["root"])==m["root_visible"]==13 and all("tīṇi" in row(i) for i in (70,71)) and 11+3+3==m["conditional_root"]==m["root_declared"]==17
before={sig(i) for i in range(1,10)}; now=[sig(i) for i in range(70,83)]
assert [s for s in now if s in before]==m["shared_root"] and len(m["shared_root"])==5 and len(set(now)-before)==8 and len(before-set(now))==4
assert [sig(i) for i in range(83,90)]==[sig(i) for i in range(98,105)] and m["object_visible"]==m["negative_root_visible"]==7
assert sig(108)=="DN>D" and sig(38)=="DN>N" and "cittasamuṭṭhānaṁ rūpaṁ" in row(108) and m["negative_object_row108_literal_mismatch"]
counts={"ekaṁ":1,"tīṇi":3,"satta":7,"nava":9,"sattarasa":17}
def parse(i):
    z=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(i).split(" (")[0]).split():
        if w in counts: z.extend([[k,counts[w]] for k in pending]); pending=[]
        else: pending.append(w)
    assert not pending
    return z
a=parse(30); b=parse(96); assert a==m["prior_summary"] and b==m["summary"] and [k for k,_ in a]==[k for k,_ in b]
changes=[[k,v,w] for (k,v),(_,w) in zip(a,b)]; assert changes==m["changes"] and len(changes)==m["summary_count"]==23
assert sum((v,w)==(9,17) for _,v,w in changes)==12 and sum((v,w)==(3,7) for _,v,w in changes)==10 and sum(v==w for _,v,w in changes)==m["summary_unchanged"]==1 and sum(v!=w for _,v,w in changes)==m["summary_changed"]==22
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R187: T9 root13/17, object7 equals negative root heads, 22/23 count changes, row108 literal contrast.")
