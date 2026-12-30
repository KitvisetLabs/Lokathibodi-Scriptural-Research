#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R162_VITAKKATTIKA_NEGATIVE_COUNTS_CLOSURE.json").read_text(encoding="utf-8"))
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
a=[[i,sig(i)] for i in range(172,179)]; b=[[i,sig(i)] for i in range(181,191)]
assert a==m["negative_kamma"] and b==m["negative_dissociation_complete"] and len(a)==7 and len(b)==10
assert m["negative_dissociation_partial"]==180 and row(180).startswith("Navippayuttapaccayā") and " paṭicca " in row(180)
assert [z for i,z in a if z in {v for j,v in b}]==m["shared_six"] and len(m["shared_six"])==6
assert {z for i,z in b}<{sig(i) for i in range(39,60)} and m["negative_dissociation_subset_positive_object"]
words={"tettiṁsa":33,"satta":7,"sattatiṁsa":37,"tevīsa":23,"ekaṁ":1,"ekādasa":11,"cuddasa":14,"bāvīsa":22,"cha":6,"pañca":5,"tīṇi":3,"ekavīsa":21,"aṭṭhavīsa":28}
neg=[[k,words[v]] for k,v in re.findall(r"([^\W\d_]+) (tettiṁsa|satta|sattatiṁsa|tevīsa|ekaṁ|ekādasa)(?=[ ,.]|$)",row(192))]
assert neg==m["negative_count"] and len(neg)==20 and dict(neg)["Nahetuyā"]==33 and dict(neg)["navippayutte"]==11
def table(s):
    return [[z.split()[:-1],words[z.split()[-1]]] for z in s.split(",") if z.strip()]
inv=table(row(197).replace("Nahetupaccayā ","").replace("…pe…",",").split(" (")[0].rstrip("."))
assert inv==m["inverse_groups"] and [["anantare","samanantare"],14] in inv
pm={k:v for ks,v in table(row(99).strip().rstrip(".")) for k in ks}
iv=[(k,v) for ks,v in inv for k in ks]
assert len(iv)==m["inverse_labels"] and sum(pm[k]!=v for k,v in iv)==m["inverse_changed"]==len(iv)
assert row(199).strip()=="Paṭiccavāro." and "paṭiccavārasadiso" in row(200)
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R162: negative kamma/dissociation, explicit count labels and dependent frame closure.")
