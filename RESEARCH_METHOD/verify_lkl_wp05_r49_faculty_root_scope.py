#!/usr/bin/env python3
"""Check complete faculty list memberships and root-context slots."""
import json,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R49_FACULTY_ROOT_SCOPE.json").read_text(encoding="utf-8"))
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
sources={r["id"]:json.loads(read(r["url"],r["blob"])) for r in p["primary_sources"]}
assert len(sources)==1 and len(p["pinned_rows"])==16
for r in p["pinned_rows"]: assert all(t in sources[r["source"]][r["segment"]] for t in r["tokens"]),r["segment"]
d=sources["V"]; ls={r["id"]:r["labels"] for r in p["lists"]}
for r in p["lists"]: assert d[r["segment"]].strip().rstrip("—").split(", ")==r["labels"] and len(r["labels"])==r["count"]
assert {x.casefold() for x in ls["rupa"]}-{x.casefold() for x in ls["arupa"]}=={"cakkhundriyaṁ","sotindriyaṁ","anaññātaññassāmītindriyaṁ"}
assert set(ls["apariyapanna"])-set(ls["arupa"])=={"anaññātaññassāmītindriyaṁ"} and set(ls["arupa"])<=set(ls["apariyapanna"])
assert [sum(p["root_slots"][k]) for k in ("all","rupa","arupa","apariyapanna")]==[9,8,8,6]
assert len(p["maps"])==len(p["cases"])==7
for r in p["maps"]: assert r["anchor"] in read(r["url"],r["blob"]),r["id"]
assert {r["base"] for r in p["cases"]}=={r["id"] for r in p["maps"]}
assert {r["lane"] for r in p["lane_status"]}==set(range(1,13))
print("R49: four complete faculty lists and root-slot contexts, 16 clauses, seven corpus links, twelve lanes.")
