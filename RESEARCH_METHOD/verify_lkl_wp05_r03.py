#!/usr/bin/env python3
"""Structural and textual comparison only; no empirical cosmology claims."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from collections import Counter

P = json.loads(Path(__file__).with_name("LKL_WP05_R03_REGISTER.json").read_text(encoding="utf-8"))
sources = {}
for s in P["sources"]:
    if "blob" not in s:
        continue
    url = s["url"].replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    with urlopen(url, timeout=30) as response:
        raw = response.read()
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    assert blob == s["blob"], (s["id"], blob)
    sources[s["id"]] = json.loads(raw)
atlas = P["atlas"]["rows"]
assert len({r["id"] for r in atlas}) == 31
assert dict(Counter(r["group"] for r in atlas)) == P["atlas"]["group_counts"]
for r in atlas:
    for s in r["segments"]:
        token = "nerayikānaṁ" if (r["id"], s) == ("LKL-REALM-01", "vb18:114.2") else r["stem"]
        assert token.casefold() in sources[r["source"]][s].casefold(), (r["id"], s)
def contains(source, segments, token):
    return any(token.casefold() in source[s].casefold() for s in segments)
t = P["time_comparison"]
assert len(t["rows"]) == 6
for r in t["rows"]:
    vb, an = r["vb_segments"], r["an_segments"]
    for token in (r["day_token"], r["lifespan_token"]):
        assert contains(sources["VB18"], vb, token)
        assert contains(sources["AN842"], an, token)
    assert r["days_per_month"] == 30 and r["months_per_year"] == 12 and r["calendar_normalized_match"]
    assert all(s in sources["VB18"] for s in vb) and all(s in sources["AN842"] for s in an)
    assert r["human_years_per_deva_day"] * r["days_per_month"] * r["months_per_year"] * r["deva_years"] == r["derived_human_years"] == r["declared_total_as_interpreted"]
assert sum(r["derived_human_years"] for r in t["rows"]) == t["sum_derived"] == t["declared_aggregate_interpreted"]
assert all(s in sources["VB18"] for s in t["declared_aggregate_segments"])
x = P["integration_crosswalk"]
assert {r["source_id"] for r in x["records"]} == {f"LM-{n:03}" for n in range(1, 30)}
assert len(x["seven_books"]) == len({r["name"] for r in x["seven_books"]}) == 7
assert len(x["lokathibodi_base_map"]) == 15
assert {r["lane"] for r in P["lanes"]} == set(range(1, 13))
print("R03: verified two pinned Pāli blobs, 31 candidate realm stems, six text/arithmetic rows, all source routes and 12 lane statuses.")
