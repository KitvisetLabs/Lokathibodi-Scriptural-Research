#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R153_SANKILITTHATTIKA_PRESENCE_LABELS.json").read_text(encoding="utf-8"))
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
x=sources["T6"]; c=p["comparison"]
def row(i): return x[f"patthana1.6:{i}.1"]
ids={"saṅkiliṭṭhasaṅkilesik":"A","asaṅkiliṭṭhasaṅkilesik":"B","asaṅkiliṭṭhaasaṅkilesik":"C"}
def sig(i,clause):
    return "".join(ids[k] for k in re.findall(r"asaṅkiliṭṭhaasaṅkilesik|asaṅkiliṭṭhasaṅkilesik|saṅkiliṭṭhasaṅkilesik",row(i).split(clause)[0].lower()))
def group(a,b,clause):
    return [[i,sig(i,clause),re.findall(r"<b>(.*?)</b>",row(i))] for i in range(a,b+1)]
a=group(84,88,"vippayuttapaccayena"); b=group(89,101,"atthipaccayena")
assert a==c["dissociation"] and b==c["presence"] and len(a)==5 and len(b)==13
assert {z[1] for z in a}<{z[1] for z in b}
words={"satta":7,"cha":6,"aṭṭha":8,"nava":9,"tīṇi":3,"terasa":13,"cattāri":4,"pañca":5}
counts=[[z.split()[0],words[z.split()[1]]] for z in row(103).strip().rstrip(".").split(", ")]
assert counts==c["counts"] and len(counts)==24 and dict(counts)["vippayutte"]==5 and dict(counts)["atthiyā"]==13
for i in c["duplicate_post"]:
    assert re.findall(r"<b>(.*?)</b>",row(i))==["Sahajātā","Pacchājātā","Pacchājātā"]
    assert "kabaḷīkāro āhāro" in row(i) and "rūpajīvitindriyañca" in row(i)
for i in c["declared_pre_missing_bold"]:
    assert "sahajātaṁ, purejātaṁ" in row(i) and re.findall(r"<b>(.*?)</b>",row(i))==["Sahajāto"]
assert len(re.findall(r"<b>(.*?)</b>",row(92)))==5
assert c["source_format_only"] and all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R153: literal dissociation/presence declarations and repeated/missing bold tags.")
