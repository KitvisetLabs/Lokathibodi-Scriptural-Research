#!/usr/bin/env python3
"""Read exact Bilara and CST bytes and compare normalized electronic readings."""
import json,hashlib,re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError,URLError
from time import sleep
p=json.loads(Path(__file__).with_name("LKL_WP05_R246_T16_MICCHATTANIYATATTIKA_PACCAYA_NEGATIVE_CST.json").read_text(encoding="utf-8"));s=p["source"]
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
    matches.append(norm(x[f"patthana1.16:{i}"])==norm(paras[j-1]))
assert sum(matches)==p["normalized_matches"]==17 and len(matches)==18
assert [pair for pair,m in zip(p["pairs"],matches) if not m]==[["54.1",3078]]
for i,j,a,b in p["variants"]:
    assert a in paras[j-1] and norm(x[f"patthana1.16:{i}"])==norm(paras[j-1].replace(a,b,1))
t15=json.loads(read(s["t15"],s["t15_blob"]))
t14=json.loads(read(s["t14"],s["t14_blob"]))
i,j,a,b=p["t15_variant"]; assert a in paras[j-1] and norm(t15[f"patthana1.15:{i}"])==norm(paras[j-1].replace(a,b,1))
i,j,a,b=p["t14_variant"]; assert a in paras[j-1] and norm(t14[f"patthana1.14:{i}"])==norm(paras[j-1].replace(a,b,1))
t13=json.loads(read(s["t13"],s["t13_blob"]))
for i,j,old,new in p["prior_variants"]:
    assert old in paras[j-1] and norm(t13[f"patthana1.13:{i}"])==norm(paras[j-1].replace(old,new,1))
assert "53asaññasattānaṃ" in paras[2589]
assert norm(t13["patthana1.13:111.1"])==norm(paras[2589].replace("53asaññasattānaṃ","asaññasattānaṃ",1))
assert all(f'n="{n}"' in paras[i-1] for n,i in [(19,3055),(20,3057),(21,3059),(22,3067),(23,3070),(24,3074),(25,3078)])
assert p["canon"]=={"books":5,"chapters":94,"lanes":12} and p["independent_manuscript"] is None and p["empirical_sensing"] is None
assert x["patthana1.16:0.3"].strip()==p["title"] and p["cst_chapter"] in paras[2983]
assert t15["patthana1.15:0.3"].strip()=="1.15. Hīnattika" and "14. Hīnattikaṃ" in paras[2969]
assert t14["patthana1.14:0.3"].strip()=="1.14. Parittārammaṇattika" and "13. Parittārammaṇattikaṃ" in paras[2826]
assert t13["patthana1.13:0.3"].strip()=="1.13. Parittattika" and "12. Parittattikaṃ" in paras[2441]
prior=json.loads(read(s["t12"],s["t12_blob"]))
assert prior["patthana1.12:0.3"].strip()=="1.12. Sekkhattika" and "11. Sekkhattikaṃ" in paras[2131]
nums={"ekaṁ":1,"pañca":5,"satta":7,"cha":6,"sattarasa":17,"nava":9,"dve":2,"tīṇi":3}
def parse(i,skip):
    a=[];pending=[]
    for w in re.sub(r"[,\.]","",re.sub(r"\([^)]*\)","",x[f"patthana1.16:{i}.1"])).split()[skip:]:
        if w=="…pe…":continue
        if w in nums:a.extend([[k,nums[w]] for k in pending]);pending=[]
        else:pending.append(w)
    assert not pending and len(a)==len(dict(a))
    return a
v=[parse(i,k) for i,k in [(50,0),(52,1),(54,1),(19,0),(21,1)]]
assert v==p["vectors"] and [len(a) for a in v]==[20,15,3,20,15] and [sum(n for _,n in a) for a in v]==[106,101,3,82,77]
assert [sum(dict(v[i+3])[k]!=n for k,n in v[i]) for i in range(2)]==[4,4]
assert "saṅkhittaṁ" in x["patthana1.16:54.1"] and "paccayavārasadiso" in x["patthana1.16:56.1"]
i,j,a,b=p["prior_markup"];assert re.findall(r"<b>(.*?)</b>",t13[f"patthana1.13:{i}"])==[a]
assert re.findall(r'<hi rend="bold">(.*?)</hi>',paras[j-1])==[b]
print("R246: 17/18 normalized exact, one spelling variant, 20/15/3 labels sums106/101/3.")
