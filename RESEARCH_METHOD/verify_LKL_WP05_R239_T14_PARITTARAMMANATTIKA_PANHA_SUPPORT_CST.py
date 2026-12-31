#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R239_T14_PARITTARAMMANATTIKA_PANHA_SUPPORT_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.14:{i}"])==norm(paras[j-1]))
assert all(matches) and len(matches)==p["normalized_matches"]==20
i,j,a,b=p["variant"]; assert a in paras[j-1] and norm(x[f"patthana1.14:{i}"])==norm(paras[j-1].replace(a,b,1))
t13=json.loads(read(s["t13"],s["t13_blob"]))
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(t13[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(t13["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(20,2905),(21,2908),(22,2911),(23,2915),(24,2917),(25,2919),(26,2922),(27,2925)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.14:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2826]
assert t13["patthana1.13:0.3"].strip()=="1.13. Parittattika" and "12. Parittattikaṃ" in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
three=[];two=[];splits=[]
for i in range(60,69):
    z=x[f"patthana1.14:{i}.1"]
    assert re.findall(r"<b>(.*?)</b>",z)==["Pakatūpanissayo"]
    bold=re.findall(r'<hi rend="bold">(.*?)</hi>',paras[2918+i-60])
    if len(bold)>1:splits.append(i)
    joined=" ".join(bold)
    assert "anantarūpanissayo" in joined and "pakatūpanissayo" in joined
    assert all(norm(q) in norm(z) for q in bold)
    (three if "ārammaṇūpanissayo" in joined else two).append(i)
assert three==p["three_support"] and two==p["two_support"] and splits==[p["split_markup"]]
assert "Anantarasadisaṁ" in x["patthana1.14:58.1"]
assert "Paṭiccavārasadisā kātabbā" in x["patthana1.14:59.1"]
assert all("cuticittaṁ" in x[f"patthana1.14:{i}.1"] and "upapatticittassa" in x[f"patthana1.14:{i}.1"] for i in (50,53))
i,j,a,b=p["prior_markup"]
assert re.findall(r"<b>(.*?)</b>",t13[f"patthana1.13:{i}"])==[a]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==[b]
print("R239: 20 exact normalized readings, support subtypes seven triple/two double; one split heading.")
