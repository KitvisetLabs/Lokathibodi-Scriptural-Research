#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R168_VITAKKATTIKA_PANHA_SUCCESSION.json").read_text(encoding="utf-8"))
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
def heads(a,b,condition):
    z=[]
    for i in range(a,b+1):
        s=re.split(r" dhammo | dhammā ",row(i),maxsplit=1)
        assert condition in s[1]
        z.append([i,tokens(s[0])+">"+tokens(s[1].split(condition)[0])])
    return z
a=heads(326,350,"anantarapaccayena"); b=heads(303,325,"adhipatipaccayena")
assert a==m["succession_heads"] and b==m["predominance_heads"]
aa={z[1] for z in a}; bb={z[1] for z in b}
assert len(aa)==25 and len(bb)==23 and len(aa & bb)==21
assert [z[1] for z in a if z[1] in bb]==m["shared"]
assert [z[1] for z in a if z[1] not in bb]==m["succession_only"]==["BC>C","BC>BC","AB>C","AB>BC"]
assert [z[1] for z in b if z[1] not in aa]==m["predominance_only"]==["A>AC","A>ABC"]
assert all(re.findall(r"<b>(.*?)</b>",row(i))==["Sahajātādhipati"] for i in (306,309))
assert heads(351,351,"samanantarapaccayena")==[[351,"A>A"]] and m["similarity_explicit_rows"]==1
assert "Anantarapaccayopi samanantarapaccayopi sadiso." in row(351) and m["similarity_declared"]
assert x["patthana1.7:352.0"].strip()=="Sahajāta"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R168: 25 succession, 23 predominance, 21 shared; one explicit similarity row.")
