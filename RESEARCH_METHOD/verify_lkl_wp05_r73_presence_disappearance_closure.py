#!/usr/bin/env python3
"""Check terminal affirmative combination parallels and specific edition variants."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R73_PRESENCE_DISAPPEARANCE_COMBINATION_CLOSURE.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
b=sources["T2"]
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"]),r["segment"]
def row(i): return b[f"patthana1.2:{i}.1"]
for r in p["pair_counts"]: assert len(row(r["row"]).strip().rstrip(".").split(", "))==r["n"]
assert row(1022).replace("Atthipaccayā","Avigatapaccayā").replace("avigate terasa","atthiyā terasa")==row(1034)
assert row(1028).replace("Natthipaccayā","Vigatapaccayā").replace("vigate satta","natthiyā satta")==row(1031)
assert row(1029).replace("Natthi","Vigata").replace("vigatanti","natthīti")==row(1032)
exact=variants=0
for r in p["clause_comparisons"]:
    xs=row(r["a"]).replace("Atthi","Avigata").replace("avigatanti","atthīti").split(". ")[:-1]; ys=row(r["b"]).split(". ")[:-1]
    assert len(xs)==len(ys)==r["n"]; e=v=0
    for i,(x,y) in enumerate(zip(xs,ys)):
        if x==y: e+=1
        else:
            assert (r["a"]==1023 and i==3 and x.replace("Avigata adhipati","Avigatādhipati")==y) or (r["a"]==1024 and i==4 and x.replace("vippayuttaṁ","vippayutta")==y)
            v+=1
    assert (e,v)==(r["exact"],r["variants"]); exact+=e; variants+=v
assert (exact,variants)==(27,2)
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R73: 18/6 reciprocal pairs, 27 exact and two explicit edition variants; affirmative closure.")
