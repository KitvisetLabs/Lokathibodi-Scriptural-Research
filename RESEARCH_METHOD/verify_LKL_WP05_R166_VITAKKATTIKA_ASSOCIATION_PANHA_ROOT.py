#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R166_VITAKKATTIKA_ASSOCIATION_PANHA_ROOT.json").read_text(encoding="utf-8"))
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
a=[]; b=[]
for i in range(249,260):
    s=row(i).split(" saṁsaṭṭho ",1); a.append([i,tokens(s[0])+">"+tokens(re.split(r" dhammo | dhammā ",s[1])[0])])
for i in range(271,282):
    s=row(i).split(" dhammo ",1); b.append([i,tokens(s[0])+">"+tokens(s[1].split("hetupaccayena")[0])])
assert a==m["association_heads"] and b==m["panha_heads"] and len({z[1] for z in a})==len({z[1] for z in b})==11
aa={z[1] for z in a}; bb={z[1] for z in b}
assert [z[1] for z in b if z[1] in aa]==m["shared"] and len(m["shared"])==7
assert [z[1] for z in a if z[1] not in bb]==m["association_only"]==["B>A","C>B","BC>B","AB>A"]
assert [z[1] for z in b if z[1] not in aa]==m["panha_only"]==["A>C","A>AC","A>BC","A>ABC"]
words={"cha":6,"pañca":5,"tīṇi":3}
inv=[[k,words[v]] for k,v in re.findall(r"([^\W\d_]+) (cha|pañca|tīṇi)(?=[ ,.]|$)",row(268))]
assert inv==m["association_inverse"] and len(inv)==8
assert row(269).strip()=="Paccanīyānulomaṁ." and "vitthāretabbo" in row(270)
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R166: equal 11 count, distinct association and Pañhā displayed sets.")
