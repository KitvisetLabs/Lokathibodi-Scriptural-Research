#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R179_PITITTIKA_T8_OPENING.json").read_text(encoding="utf-8"))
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
x=sources["T8"]; m=p["comparison"]
ids={"pītisahagat":"P","sukhasahagat":"S","upekkhāsahagat":"U"}
def row(i): return x[f"patthana1.8:{i}.1"]
def tokens(s): return "".join(ids[k] for k in re.findall(r"pītisahagat|sukhasahagat|upekkhāsahagat",s.lower()))
def heads(a,b):
    z=[]
    for i in range(a,b+1):
        s=row(i).split(" paṭicca ",1)
        z.append([i,tokens(s[0])+">"+tokens(re.split(r" uppajjati | uppajjanti ",s[1],maxsplit=1)[0])])
    return z
a=heads(1,10); b=heads(14,23)
assert a==m["positive"] and b==m["negative"] and len({z[1] for z in a})==10 and [z[1] for z in a]==[z[1] for z in b]
assert all("nahetupaccayā" in row(i) and "ahetukaṁ" in row(i) for i in range(14,24))
assert "Vicikicchāsahagate" in row(20) and "Vicikicchāsahagate" not in row(7)
labels=[w for w in re.sub(r"[,\.]","",row(12)).split() if w not in ("dasa","sabbattha")]
assert labels==m["positive_summary_labels"] and len(labels)==23 and "pacchājāte" not in labels and "sabbattha dasa" in row(12)
assert m["positive_declared_count"]==10 and m["negative_jhana_heads"]==[29,30] and all("najhānapaccayā" in row(i) for i in (29,30))
assert "najhāne dve" in row(32) and m["negative_jhana_count"]==2 and "magge ekaṁ" in row(36) and m["negative_positive_path_count"]==1
assert "paṭiccavārasadisā" in row(38) and m["similarity_five_frames"]
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R179: T8 opening 10/10 identical heads, unequal bodies; grouped source scope.")
