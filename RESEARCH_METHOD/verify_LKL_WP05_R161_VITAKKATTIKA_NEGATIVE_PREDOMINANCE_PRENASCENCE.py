#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R161_VITAKKATTIKA_NEGATIVE_PREDOMINANCE_PRENASCENCE.json").read_text(encoding="utf-8"))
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
a=[[i,sig(i)] for i in range(142,154)]; b=[[i,sig(i)] for i in range(155,167)]; c=[[i,sig(i)] for i in range(168,171)]
assert a==m["predominance"] and b==m["prenascence"] and c==m["repetition_bridge"]==[[168,"A>A"],[169,"B>B"],[170,"C>C"]]
assert [i for i,z in a+b if z.endswith(">")]==m["partial_headers"]==[151,152,164]
aa=[z for i,z in a if not z.endswith(">")]; bb=[z for i,z in b if not z.endswith(">")]
assert len(aa)==10 and len(bb)==11 and [z for z in aa if z in bb]==m["shared_complete"] and len(m["shared_complete"])==9
assert [z for z in aa if z not in bb]==m["predominance_only_complete"]==["BC>A"]
assert [z for z in bb if z not in aa]==m["prenascence_only_complete"]==["BC>B","BC>BC"]
assert m["predominance_continuation"]==153 and "dhammo uppajjati …pe… avitakkavicāramatto dhammo uppajjati" in row(153)
assert "Naārammaṇasadisaṁ" in row(154) and "napurejātasadisaṁ" in row(171)
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R161: partial negative predominance/prenascence heads and reference scope.")
