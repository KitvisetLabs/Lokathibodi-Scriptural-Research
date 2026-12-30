#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R192_DASSANENAPAHATABBATTIKA_PANHA_SUPPORT.json").read_text(encoding="utf-8"))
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
    a,b=re.split(r" dhammo | dhammā ",row(i),maxsplit=1); return tok(a)+">"+tok(re.split(r" dhammassa| …pe…",b)[0])
for k,(a,b) in m["ranges"].items(): assert [[i,sig(i)] for i in range(a,b+1)]==m["groups"][k]
assert [sig(i) for i in range(158,166)]==[sig(i) for i in range(201,209)] and m["support_visible"]==8
assert [sig(i) for i in range(176,183)]==[sig(i) for i in range(201,209) if sig(i)!="B>D"] and m["succession_visible"]==7 and "Anantarasadisaṁ" in row(183)
assert len(m["groups"]["coarising"])==m["coarising_visible"]==5 and all("tīṇi" in row(i) for i in (184,185)) and 3+3+3==m["coarising_conditional"]==9
assert {sig(i) for i in range(189,192)}<{sig(i) for i in range(184,189)} and m["mutual_visible"]==3
assert len(m["groups"]["dependence"])==m["dependence_visible"]==9 and all("tīṇi" in row(i) for i in (192,193)) and 7+3+3==m["dependence_conditional"]==13
pref=[[i,re.findall(r"ārammaṇūpanissayo|anantarūpanissayo|pakatūpanissayo",row(i).split("—")[1].split("…pe…")[0])] for i in range(201,209)]
assert pref==m["support_prefixes"] and sum(len(v)==3 for _,v in pref)==m["support_triple_prefix"]==5 and sum(len(v)==2 for _,v in pref)==m["support_double_prefix"]==3
assert sum("<b>Pakatūpanissayo</b>" in row(i) for i in range(201,209))==m["support_bold_pakata"]==8
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None and not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None and {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R192: 7 succession, 5/9 co-arising, 3 mutuality, 9/13 dependence, 8 support heads.")
