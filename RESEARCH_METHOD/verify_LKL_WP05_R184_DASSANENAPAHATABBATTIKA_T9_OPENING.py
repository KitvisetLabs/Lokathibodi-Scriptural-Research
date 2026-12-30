#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R184_DASSANENAPAHATABBATTIKA_T9_OPENING.json").read_text(encoding="utf-8"))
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
    ids={"dassanena":"D","bhāvanāya":"B","N":"N"}
    return "".join(ids[k] for k in re.findall(r"dassanena|bhāvanāya|N",s.lower().replace("nevadassanena nabhāvanāya","N")))
def sig(i):
    a,b=row(i).split(" dhammaṁ paṭicca "); return tok(a)+">"+tok(re.split(r" dhammo uppajjati| dhammā uppajjanti",b)[0])
for k,(a,b) in m["ranges"].items(): assert [[i,sig(i)] for i in range(a,b+1)]==m["groups"][k]
assert len({sig(i) for i in range(1,10)})==9
assert [sig(i) for i in range(10,13)]==[sig(i) for i in range(32,35)]
assert [sig(i) for i in range(13,18)]==[sig(i) for i in range(19,24)]
assert all("tīṇi" in row(i) for i in (13,14,19,20)) and 3+3+1+1+1==9
assert all(sig(i).endswith(">N") for i in range(35,40))
assert x["patthana1.9:24.0"].strip()=="Aññamañña" and "sahajātapaccayā" in row(25) and all("aññamaññapaccayā" in row(i) for i in (24,26)) and m["mutuality_heading_literal_mismatch"]
counts={"nava":9,"tīṇi":3,"ekaṁ":1}; z=[]; pending=[]
for w in re.sub(r"[,\.]","",row(30).split(" (")[0]).split():
    if w in counts: z.extend([[k,counts[w]] for k in pending]); pending=[]
    else: pending.append(w)
assert not pending and z==m["summary"] and len(z)==m["positive_labels"]==23
assert sum(v==9 for _,v in z)==m["nine_count"]==12 and sum(v==3 for _,v in z)==m["three_count"]==10 and sum(v==1 for _,v in z)==m["one_count"]==1
assert "pacchājāte" not in dict(z) and m["source_emendation"] is None and m["formal_complement_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R184: T9 opening, nine root, five grouped, exact row25 label mismatch preserved.")
