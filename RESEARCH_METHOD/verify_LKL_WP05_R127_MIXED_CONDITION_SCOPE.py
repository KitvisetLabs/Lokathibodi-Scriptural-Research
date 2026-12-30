#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R127_MIXED_CONDITION_SCOPE.json").read_text(encoding="utf-8"))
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
import sys
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
for r in p["pinned_rows"]: assert all(v in sources[r["source"]][r["segment"]] for v in r["tokens"])
import html
b=p["bjt"]
for attempt in range(5):
    try:
        with urlopen(b["url"],timeout=40) as response: raw=response.read()
        break
    except (HTTPError,URLError,TimeoutError):
        if attempt==4: raise
        sleep(2**attempt)
assert len(raw)==b["bytes"] and hashlib.sha256(raw).hexdigest()==b["sha256"]
s=" ".join(html.unescape(re.sub("<[^>]*>"," ",raw.decode("utf-8"))).split()); v=s[s.index("3. Vipākattikaṃ."):s.index("Vipākattikaṃ niṭṭhitaṃ",s.index("3. Vipākattikaṃ."))]
a=v.index("[BJT Page 290]"); end=v.index("Sahajātavāro. Paccayavāro.",a)+len("Sahajātavāro. Paccayavāro.")
assert p["bjt_p290"]["anchor"] in v[a:end] and p["bjt_p290"]["closure"] in v[a:end]
m=p["mixed"]
assert [m[k] for k in ("positive_root_then_negative_resultant","positive_two_roots_then_negative_resultant","positive_three_roots_then_negative_resultant")]==[5,2,2]
assert [m[k] for k in ("negative_root_then_positive_resultant","negative_two_roots_then_positive_resultant","negative_six_roots_then_positive_resultant")]==[9,3,3]
assert m["full_expansion_proven"] is None and not p["bjt_p290"]["visual_print_verified"]
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R127: mixed directional conditional counts and source-limited coarising closure.")
