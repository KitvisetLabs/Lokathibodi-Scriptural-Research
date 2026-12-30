#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R170_VITAKKATTIKA_PANHA_MUTUALITY.json").read_text(encoding="utf-8"))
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
a=heads(382,409,"aññamaññapaccayena"); b=heads(352,381,"sahajātapaccayena")
assert a==m["mutuality_heads"] and b==m["coarising_heads"]
aa={z[1] for z in a}; bb={z[1] for z in b}
assert len(aa)==28 and len(bb)==30 and aa<bb
assert [z[1] for z in a if z[1] in bb]==m["shared"] and len(m["shared"])==28
assert [z[1] for z in a if z[1] not in bb]==m["mutuality_only"]==[]
assert [z[1] for z in b if z[1] not in aa]==m["coarising_only"]==["AC>C","ABC>C"]
assert "vatthussa" in row(384) and m["body_384"] and "cittasamuṭṭhānānaṁ rūpānaṁ" in row(354) and m["body_354"]
assert x["patthana1.7:410.0"].strip()=="Nissaya"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R170: 28 mutuality heads proper subset of 30 co-arising; body differs.")
