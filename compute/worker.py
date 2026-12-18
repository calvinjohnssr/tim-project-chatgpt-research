#!/usr/bin/env python3
"""Restricted Azure worker. Never executes code obtained from a queue."""
import os, json, time, math, base64, pathlib, urllib.request, urllib.error, re, tempfile
REPO = "calvinjohnssr/tim-project-chatgpt-research"
API = "https://api.github.com/repos/" + REPO + "/contents/"
TOKEN = os.environ["TIM_GITHUB_TOKEN"]
STATE = pathlib.Path(os.environ.get("TIM_STATE_DIR", str(pathlib.Path.home()/".tim-worker")))
STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
def api(path, payload=None):
    headers={"Authorization":"Bearer "+TOKEN,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"TIM-restricted-worker"}
    req=urllib.request.Request(API+path,headers=headers,data=None if payload is None else json.dumps(payload).encode(),method="GET" if payload is None else "PUT")
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)
def read(path):
    return json.loads(base64.b64decode(api(path)["content"]))
def calculate(job):
    if job.get("type") != "d2_background": raise ValueError("Unsupported job type")
    eps=float(job["epsilon"]); ac=float(job["a_c"]); aa=job["a"]
    if not (0<=eps<=1 and 0.01<=ac<=2 and isinstance(aa,list) and 1<=len(aa)<=10000): raise ValueError("Invalid bounds")
    out=[]
    for a in aa:
        a=float(a)
        if not 0<a<=10: raise ValueError("Invalid scale factor")
        u=(a/ac)**3
        out.append({"a":a,"retained_fraction":math.exp(-eps*(-math.expm1(-u))),"w_eff":eps*u*math.exp(-u)})
    return {"job":job,"rows":out,"scope":"Background identity only; no likelihood or Boltzmann simulation"}
def once():
    job=read("compute/queue.json")
    jid=job["id"]
    if not isinstance(jid,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}",jid): raise ValueError("Invalid ID")
    path="compute/results/"+jid+".json"
    try:
        existing=read(path)
        if existing.get("job") != job: raise ValueError("Job ID reused with different inputs")
        return
    except urllib.error.HTTPError as e:
        if e.code!=404: raise
    result=calculate(job)
    content=json.dumps(result,indent=2,allow_nan=False)+"\n"
    fd,tmp=tempfile.mkstemp(dir=STATE)
    with os.fdopen(fd,"w") as f: f.write(content); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,STATE/(jid+".json"))
    api(path,{"message":"Record Azure computation "+jid,"content":base64.b64encode(content.encode()).decode(),"branch":"main"})
    if read(path)!=result: raise RuntimeError("Read-back mismatch")
    print("Verified "+jid,flush=True)
if __name__=="__main__":
    while True:
        try: once()
        except Exception as e: print("Worker error:",type(e).__name__,flush=True)
        time.sleep(300)
