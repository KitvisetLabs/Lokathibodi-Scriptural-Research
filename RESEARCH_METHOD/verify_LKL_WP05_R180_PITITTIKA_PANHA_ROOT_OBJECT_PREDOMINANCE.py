#!/usr/bin/env python3
"""Verify co-arising scope and decisive support alternatives."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R180_PITITTIKA_PANHA_ROOT_OBJECT_PREDOMINANCE.json").read_text(encoding="utf-8"))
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
def grouped(a,b):
    z=[]
    for i in range(a,b+1):
        s=re.split(r" dhammo | dhammā ",row(i).split("—")[0])
        out=" dhammo ".join(s[1:]).split(" dhammassa")[:-1]
        z.append([i,[tokens(s[0])+">"+tokens(v.split(" dhammo ")[-1]) for v in out]])
    return z
a=grouped(39,44); b=grouped(45,53); c=grouped(54,69)
assert a==m["root_grouped"] and b==m["object_grouped"] and c==m["predominance_grouped"]
flat=lambda v:[s for _,ss in v for s in ss]
assert len(a)==m["root_displayed_rows"]==6 and len(set(flat(a)))==m["root_visible_outcomes"]==10
assert len(b)==m["object_displayed_rows"]==9 and len(set(flat(b)))==m["object_visible_outcomes"]==16
assert len(c)==m["predominance_displayed_rows"]==16 and flat(c)==flat(b)
tags=[[i,re.findall(r"<b>(.*?)</b>",row(i))] for i,_ in c]
assert tags==m["bold_tags"]
assert [i for i,_ in c if "ārammaṇādhipati, sahajātādhipati" in row(i).split("<b>")[0]]==m["both_prefix_rows"] and len(m["both_prefix_rows"])==10
assert [i for i,v in tags if len(v)==2]==m["both_bold_rows"]==[54,55,57,58]
assert [i for i,v in tags if len(v)==1 and v[0].lower()=="ārammaṇādhipati"]==m["object_only_bold_rows"] and len(m["object_only_bold_rows"])==6
assert x["patthana1.8:70.0"].strip()=="Anantara"
assert m["full_expansion_proven"] is None and m["empirical_causality"] is None
assert not p["conditions"]["source_emendation"] and p["conditions"]["actual_empirical_validation"] is None
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R180: grouped 6/10 root, 9/16 object; 16 predominance and prefix-tag scope.")
