#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R163_VITAKKATTIKA_SUPPORT_ROOT.json").read_text(encoding="utf-8"))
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
def sig(i,sep):
    s=row(i).split(sep,1)
    return tokens(s[0])+">"+tokens(re.split(r" dhammo | dhammā ",s[1])[0])
a=[[i,sig(i," paṭicca ")] for i in range(2,39)]; b=[[i,sig(i," paccayā ")] for i in range(201,216)]
assert a==m["root"] and b==m["support"] and len(b)==15
complete=[z for z in b if not z[1].endswith(">")]
assert complete==m["complete_leading"] and len(complete)==14 and {z[1] for z in complete}<{z[1] for z in a} and m["all_complete_in_root"]
assert [i for i,z in b if z.endswith(">")]==m["partial_leading"]==[202]
assert m["resumed_outcome_row"]==210 and row(210).count("dhammaṁ paccayā")>=2 and "satta pañhā kātabbā" in row(210)
assert "Avasesesu dvīsu ghaṭanesu" in row(216) and "Hetupaccayo" in row(217)
assert "Adhipatiyā sattatiṁsa" in row(218) and "purejāte ca āsevane ca ekavīsa" in row(218)
assert "adhipatiyā tevīsa" in row(99) and "purejāte ekādasa" in row(99) and "āsevane ekādasa" in row(99)
assert m["explicit_count_exceptions"]==[["adhipatiyā",23,37],["purejāte",11,21],["āsevane",11,21]]
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R163: support root partial leading heads and three explicit count exceptions.")
