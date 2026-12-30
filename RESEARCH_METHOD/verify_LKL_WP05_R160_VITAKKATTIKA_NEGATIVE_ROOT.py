#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R160_VITAKKATTIKA_NEGATIVE_ROOT.json").read_text(encoding="utf-8"))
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
def sig(i):
    s=row(i).split(" paṭicca ",1)
    return tokens(s[0])+">"+tokens(re.split(r" dhammo | dhammā ",s[1])[0])
a=[[i,sig(i)] for i in range(2,39)]; b=[[i,sig(i)] for i in range(102,135)]; c=[[i,sig(i)] for i in range(135,142)]
assert a==m["positive_root"] and b==m["negative_root"] and c==m["negative_object"]
aa={z[1] for z in a}; bb={z[1] for z in b}
assert len(aa)==37 and len(bb)==33 and bb<aa
assert [z for z in a if z[1] not in bb]==m["positive_only"]==[[9,"B>B"],[13,"B>BC"],[29,"BC>B"],[32,"BC>BC"]]
assert len(c)==7 and len({z[1] for z in c})==7 and all(z[1].endswith(">C") for z in c) and m["negative_object_all_C"]
assert all("nahetupaccayā" in row(i) for i in range(102,135)) and all("naārammaṇapaccayā" in row(i) for i in range(135,142))
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R160: 33 negative root and seven negative object displayed signatures.")
