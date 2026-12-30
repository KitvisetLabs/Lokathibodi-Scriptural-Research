#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R177_VITAKKATTIKA_PANHA_PRESENCE_COUNTS.json").read_text(encoding="utf-8"))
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
a=[]
for i in range(563,589):
    if "atthipaccayena" not in row(i) or not re.search(r" dhammo | dhammā ",row(i)): continue
    s=re.split(r" dhammo | dhammā ",row(i),maxsplit=1)
    a.append([i,tokens(s[0])+">"+tokens(s[1].split("atthipaccayena")[0])])
assert a==m["presence_heads"] and len({z[1] for z in a})==m["presence_displayed"]==24
words={"ekādasa":11,"ekavīsa":21,"tevīsa":23,"pañcavīsa":25,"tiṁsa":30,"aṭṭhavīsa":28,"pañca":5,"soḷasa":16,"nava":9}
s=[[k,words[v]] for k,v in re.findall(r"([^ ,]+) (ekādasa|ekavīsa|tevīsa|pañcavīsa|tiṁsa|aṭṭhavīsa|pañca|soḷasa|nava)(?=[ ,.]|$)",row(591))]
assert s==m["summary"] and len(s)==24 and len(dict(s))==24
assert dict(s)["atthiyā"]==m["presence_declared"]==30 and m["presence_declared"]-len(a)==m["missing_independently_displayed"]==6
assert [dict(s)[k] for k in ("nissaye","vipāke","āhāre","indriye","jhāne","magge")]==[30,21,11,11,21,16]
assert dict(s)["natthiyā"]==dict(s)["vigate"]==dict(s)["anantare"]==25 and dict(s)["avigate"]==30
assert "anantarasadisaṁ" in row(590) and "avigataṁ atthisadisaṁ" in row(590) and m["declared_similarity"]
assert [[i,row(i).count("<b>")] for i in (571,578,582,588)]==m["bold_counts"]==[[571,5],[578,3],[582,7],[588,3]]
assert x["patthana1.7:594.0"].strip()=="Paccanīyuddhāra"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R177: positive summary 24 labels; presence 24 displayed versus declared 30.")
