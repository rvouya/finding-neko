"""Unduh tekstur CC0 dari Poly Haven. python get_tex.py <folder> id id ..."""
import sys,json,os,hashlib,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
out=sys.argv[1]; H={"User-Agent":"texture-fetch/1.0"}
def get(url): return u.urlopen(u.Request(url,headers=H),timeout=40).read()
def one(i):
    d=json.loads(get("https://api.polyhaven.com/files/"+i)); r=[]
    for m,s in (("Diffuse","diff"),("nor_gl","nor"),("arm","arm")):
        f=os.path.join(out,f"{i}_{s}.jpg")
        if m not in d: r.append(s+" TIDAK ADA"); continue
        x=d[m]["2k"]["jpg"]
        if not os.path.exists(f):
            b=get(x["url"]); assert hashlib.md5(b).hexdigest()==x["md5"]; open(f,"wb").write(b)
        r.append(f"{s} {os.path.getsize(f)//1024}K")
    return i,r
def safe(i):
    try: return one(i)
    except Exception as e: return i,repr(e)
for x in T(5).map(safe,sys.argv[2:]): print(*x)
