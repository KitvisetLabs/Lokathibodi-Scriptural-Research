#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R211_T11_PANHA_DISSOCIATION_PRESENCE_CST.json").read_text(encoding="utf-8"));s=p["source"]
def read(url,blob):
    for attempt in range(5):
        try:
            with urlopen(url,timeout=30) as f: raw=f.read()
            break
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or attempt==4: raise
        except (URLError,TimeoutError):
            if attempt==4: raise
        sleep(2**attempt)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==blob
    return raw
x=json.loads(read(s["bilara"],s["bilara_blob"])); raw=read(s["cst"],s["cst_blob"]);assert len(raw)==s["cst_bytes"]
paras=re.findall(r"<p\b[^>]*>[\s\S]*?</p>",raw.decode("utf-16"))
def norm(z):
    z=re.sub(r"<note>[\s\S]*?</note>","",z)
    z=re.sub(r'<hi rend="paranum">.*?</hi><hi rend="dot">.*?</hi>',"",z)
    z=re.sub(r"<[^>]+>","",z)
    z=re.sub(r"\(\d+\)\s*$","",z)
    return re.sub(r"[\s.,—–…()]","",z.replace("ṃ","ṁ")).lower()
matches=[]
for i,j in p["pairs"]:
    matches.append(norm(x[f"patthana1.11:{i}.1"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==16
assert all(f'n="{n}"' in paras[i-1] for n,i in [(64,2081),(65,2087),(66,2091),(67,2094),(68,2100)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
nums={"satta":7,"dasa":10,"cha":6,"nava":9,"tīṇi":3,"terasa":13,"ekaṁ":1,"pañca":5}
z=x["patthana1.11:209.1"]
vector=[]
for item in z.strip().rstrip(".").split(","):
    label,n=item.strip().split()
    vector.append([label,nums[n]])
assert vector==p["positive_vector"] and len(vector)==24 and sum(n for _,n in vector)==161
assert dict(vector)["vippayutte"]==5 and dict(vector)["atthiyā"]==13
b=x["patthana1.11:207.1"];c=paras[2094]
assert re.findall(r"<b>(.*?)</b>",b)==p["repeated_marked_labels_207"]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',c)==p["repeated_marked_labels_207"]
assert all(k in b for k in ("kabaḷīkāro āhāro","rūpajīvitindriyañca"))
assert p["visible"]=={"dissociation":5,"presence":10,"presence_declared":13}
print("R211: 16/16 matches, presence ten displayed/13 declared, 24 labels/161 sum, repeated literal labels retained.")
