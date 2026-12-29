#!/usr/bin/env python3
"""Check precise textual comparisons, not clinical or supernatural outcomes."""
import json
import hashlib
from pathlib import Path
from urllib.request import urlopen
p = json.loads(Path(__file__).with_name("LKL_WP05_R05_BREATH.json").read_text(encoding="utf-8"))
docs = []
for r in p["sources"]:
    url = r["url"].replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    with urlopen(url, timeout=30) as res:
        raw = res.read()
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == r["blob"]
    docs.append(json.loads(raw))
mn, vb = docs
assert {r["step"] for r in p["rows"]} == set(range(1,17))
for r in p["rows"]:
    for k in ("mn_segment","mn_reprise"):
        s = mn[r[k]].casefold()
        assert r["token"].casefold() in s and "assas" in s and "passas" in s
assert {r["group"] for r in p["groups"]} == {1,2,3,4}
for r in p["groups"]:
    assert r["token"] in mn[r["mn_segment"]]
    assert r["token"] in vb[r["vb_sutta_segment"]]
    assert r["token"] in vb[r["vb_abhidhamma_segment"]]
    assert "lokuttaraṁ" in vb[r["vb_abhidhamma_segment"]]
print("R05: 16 steps, 32 token/reprise checks, 12 category links, 4 Abhidhamma context checks.")
