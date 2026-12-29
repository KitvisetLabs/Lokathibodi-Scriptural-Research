#!/usr/bin/env python3
"""Verify resultant and nutriment mixed scopes and missing punctuation."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R86_MIXED_RESULTANT_NUTRIMENT.json").read_text(encoding="utf-8"))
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
def items(i): return re.split(r"(?:paccayā |(?:anti|īti) )",row(i))[-1].split(" [")[0].strip().rstrip(".").split(", ")
for i,j in p["pairs"]: assert items(i)==items(j)
assert [x.replace("na ","na") for x in items(1233)]==items(1307) and items(1233)!=items(1307)
assert [len(items(i)) for i in [*range(1306,1312),*range(1313,1324)]]==p["conditions"]["counts"]
assert [x for x in items(1313) if x.split()[0] not in {"nasahajāte","nanissaye"}]==items(1315)
assert "napurejāte ekaṁ napacchājāte ekaṁ" in items(1320)
normalized=", ".join(items(1320)).replace("napurejāte ekaṁ napacchājāte ekaṁ","napurejāte ekaṁ, napacchājāte ekaṁ").split(", ")
assert len(normalized)==17 and [x for x in normalized if not x.startswith("nasampayutte ")]==items(1321)
assert all(x.split()[-1]=="ekaṁ" for i in range(1306,1312) for x in items(i))
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13)) and p["conditions"]["actual_empirical_validation"] is None
print("R86: six exact resultant/nutriment pairs, spacing and missing comma retained.")
