#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R151_SANKILITTHATTIKA_TEMPORAL_SUPPORT.json").read_text(encoding="utf-8"))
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
groups=[(42,48,"anantarapaccayena"),(49,56,"upanissayapaccayena"),(57,59,"purejātapaccayena"),(60,62,"pacchājātapaccayena"),(63,65,"āsevanapaccayena")]
out=[[[i,sig(i,"samanantarapaccayena" if i==49 else clause)] for i in range(a,b+1)] for a,b,clause in groups]
assert out==c["groups"] and list(map(len,out))==[7,8,3,3,3]
sets=[{r[1] for r in g} for g in out]
assert sets[1]-sets[0]==set(c["support_extra"])=={"AC"} and sets[0]<sets[1]
assert sets[4]<sets[0] and sets[4]==set(c["repetition_subset"])=={"AA","BB","BC"}
assert sets[2]&sets[3]==set(c["pre_post_shared"])=={"BB"}
labels=[[i,[v for v in ("ārammaṇūpanissayo","anantarūpanissayo","pakatūpanissayo") if v in row(i).split("<b>")[0]],re.findall(r"<b>(.*?)</b>",row(i))] for i in range(49,57)]
assert labels==c["support_labels"] and sum(z[2]==["Pakatūpanissayo"] for z in labels)==c["support_bold"]==8
assert sorted(len(z[1]) for z in labels)==[0,2,2,3,3,3,3,3]
assert all(c[k] is None for k in ("full_expansion_proven","empirical_causality"))
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R151: immediate, decisive support and temporal predicate scopes.")
