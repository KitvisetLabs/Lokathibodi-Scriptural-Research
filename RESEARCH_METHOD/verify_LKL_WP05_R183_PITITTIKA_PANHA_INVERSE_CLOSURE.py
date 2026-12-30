#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R183_PITITTIKA_PANHA_INVERSE_CLOSURE.json").read_text(encoding="utf-8"))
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
x=sources["T8"]; m=p["comparison"]
ids={"pītisahagat":"P","sukhasahagat":"S","upekkhāsahagat":"U"}
def row(i): return x[f"patthana1.8:{i}.1"]
def tok(s): return "".join(ids[k] for k in re.findall(r"pītisahagat|sukhasahagat|upekkhāsahagat",s.lower()))
a=[]
for i in range(125,141):
    s=re.split(r" dhammo | dhammā ",row(i)); a.append([i,tok(s[0])+">"+tok(s[1].split(" dhammassa")[0]),re.findall(r"(ārammaṇa|sahajāta|upanissaya|kamma)paccayena",row(i))])
assert a==m["inverse"] and len({r[1] for r in a})==m["inverse_count"]==16
assert all({"ārammaṇa","upanissaya","kamma"}<=set(r[2]) for r in a)
assert sum("sahajāta" in r[2] for r in a)==m["inverse_coarising_present"]==10 and sum("sahajāta" not in r[2] for r in a)==m["inverse_coarising_not_displayed"]==6
def neg(i): return [w for w in re.sub(r"[,\.]","",row(i)).split() if w.lower().startswith(("na","no"))]
assert neg(141)==m["negative"] and len(neg(141))==m["negative_count"]==24 and "sabbattha soḷasa" in row(141) and m["negative_declared_each"]==16
assert neg(144)==m["mixed_positive_root"] and len(neg(144))==m["mixed_positive_root_count"]==17 and "sabbattha dasa" in row(144) and m["mixed_positive_root_each"]==10
def summary(i,skip=0):
    result=[]; pending=[]
    for w in re.sub(r"[,\.]","",row(i)).split()[skip:]:
        if w in ("dasa","soḷasa"):
            result.extend([[k,10 if w=="dasa" else 16] for k in pending]); pending=[]
        else: pending.append(w)
    assert not pending
    return result
z=summary(147,1); pos=summary(122)
assert pos==m["positive_summary"] and z==m["mixed_negative_root"]==pos[1:] and len(z)==m["mixed_negative_root_count"]==20
assert sum(v==16 for _,v in z)==7 and sum(v==10 for _,v in z)==13
assert row(150).strip()=="Pītittikaṁ niṭṭhitaṁ."
assert m["formal_complement_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R183: inverse 16, co-arising displayed10, negative24, mixed17/20, explicit Pītittika closure.")
