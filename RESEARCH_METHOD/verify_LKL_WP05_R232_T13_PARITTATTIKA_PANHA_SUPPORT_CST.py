#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R232_T13_PARITTATTIKA_PANHA_SUPPORT_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    z=re.sub(r"\(\d+\)\.?\s*$","",z)
    return re.sub(r"[\s.,—–…()]","",z.replace("ṃ","ṁ")).lower()
matches=[]
for i,j in p["pairs"]:
    matches.append(norm(x[f"patthana1.13:{i}"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==22
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(x[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(x["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(69,2726),(70,2729),(71,2732),(72,2740),(73,2743),(74,2746)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.13:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
g=[[x[f"patthana1.13:{i}.1"] for i in range(a,b+1)] for a,b in [(190,200),(208,220),(221,229)]]
h=[[re.split(r" (?:sahajāta|nissaya)paccayena",z)[0] for z in gg] for gg in g[:2]]
assert set(h[0])<set(h[1]) and [z for z in h[1] if z not in h[0]]==p["new_heads"]
assert [len(gg) for gg in g[1:]]==p["visible"]==[13,9]
assert [sum("paṭisandhikkhaṇe" in z.lower() for z in gg) for gg in g[:2]]==[7,7]
assert [sum("rūpānaṁ" in z for z in gg) for gg in g[:2]]==[7,7]
three=[];two=[]
for i in range(221,230):
    z=x[f"patthana1.13:{i}.1"]
    assert re.findall(r"<b>(.*?)</b>",z)==["Pakatūpanissayo"]
    bold=re.findall(r'<hi rend="bold">(.*?)</hi>',paras[2739+i-221])
    assert len(bold)==1 and "anantarūpanissayo" in bold[0] and "pakatūpanissayo" in bold[0]
    assert norm(bold[0]) in norm(z)
    (three if "ārammaṇūpanissayo" in bold[0] else two).append(i)
assert three==p["three_support"] and two==p["two_support"]
print("R232: 22 exact normalized readings; Nissaya adds 2 heads; distinct markup placement across nine Upanissaya frames.")
