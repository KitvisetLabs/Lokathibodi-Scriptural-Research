#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R164_VITAKKATTIKA_SUPPORT_NEGATIVE_COUNTS.json").read_text(encoding="utf-8"))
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
    s=row(i).split(" paccayā ",1)
    return tokens(s[0])+">"+tokens(re.split(r" dhammo | dhammā ",s[1])[0])
a=[[i,sig(i)] for i in range(234,242)]
assert a==m["support_kamma_leading"] and len(a)==8
assert "Savitakkasavicāro dhammo …pe…" in row(235) and "savitakkasavicāro …pe…" in row(236) and "Avitakkavicāramatto …pe…" in row(236)
words={"tettiṁsa":33,"satta":7,"sattatiṁsa":37,"tevīsa":23,"ekaṁ":1,"ekādasa":11}
neg=[[k,words[v]] for k,v in re.findall(r"([^\W\d_]+) (tettiṁsa|satta|sattatiṁsa|tevīsa|ekaṁ|ekādasa)(?=[ ,.]|$)",row(192))]
g=[[z.split()[:-1],words[z.split()[-1]]] for z in row(243).strip().rstrip(".").split(", ")]
labels=[[k,v] for ks,v in g for k in ks]
assert neg==m["paṭicca_negative"] and g==m["support_grouped_negative"] and labels==m["support_labels"] and len(g)==15 and len(labels)==20
assert [k for k,v in neg]==[k for k,v in labels]
changes=[[k,dict(neg)[k],v] for k,v in labels if dict(neg)[k]!=v]
assert changes==m["changed"]==[["nakamme",7,11],["navipāke",23,37]] and len(labels)-len(changes)==m["unchanged"]==18
assert "Navipāke sattatiṁsa" in row(242) and m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R164: negative support grouped counts, two differences and partial continuation.")
