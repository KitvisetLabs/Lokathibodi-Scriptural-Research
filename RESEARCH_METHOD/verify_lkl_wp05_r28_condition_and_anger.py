#!/usr/bin/env python3
"""Check pinned anger group and conditional clause distinctions and base anchors, not doctrine or efficacy."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R28_CONDITION_AND_ANGER.json").read_text(encoding="utf-8"))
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
s=json.loads(read(p["primary"]["url"],p["primary"]["blob"]))
assert len(p["pinned_rows"])==17 and sum(len(r["tokens"]) for r in p["pinned_rows"])==27
for r in p["pinned_rows"]: assert all(t in s[r["segment"]] for t in r["tokens"]),r["segment"]
text=s["vb17:311.2"]
assert text.count("paṭicca")==8 and len(text.split(", "))==9 and "ārakkhādhikaraṇaṁ" in text
assert len(p["seq"])==9 and len(set(p["seq"]))==9
assert all(t in text for t in p["seq"])
for i,verb in enumerate(("acarī","caratī","carissatī","acari","carati","carissatī","acari","carati","carissatī")): assert verb in s[f"vb17:308.{i+2}"]
assert "aṭṭhāne" in s["vb17:316.6"] and "nava" in s["vb17:308.11"] and "dasa" in s["vb17:316.7"]
assert len(p["negative_cases"])==4 and len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R28: 27 pinned terms, eight paṭicca links and distinct terminal clause, nine/ten anger categories, seven exact corpus anchors, 12 lanes.")
