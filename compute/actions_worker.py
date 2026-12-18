#!/usr/bin/env python3
"""Bounded, deterministic D2 calculation with resumable per-job checkpoint."""
import hashlib, json, math, os, pathlib, re, subprocess, tempfile
ROOT = pathlib.Path(__file__).resolve().parent
QUEUE = ROOT / "queue.json"
RESULTS = ROOT / "results"
def atomic(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    with os.fdopen(fd, "w") as f:
        json.dump(obj, f, indent=2, allow_nan=False); f.write("\n"); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
def main():
    job = json.loads(QUEUE.read_text())
    jid = job["id"]
    if not isinstance(jid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", jid): raise ValueError("Invalid job ID")
    if job["type"] != "d2_background": raise ValueError("Unsupported job")
    eps, ac = float(job["epsilon"]), float(job["a_c"])
    aa = [float(a) for a in job["a"]]
    if not (0 <= eps <= 1 and .01 <= ac <= 2 and 1 <= len(aa) <= 10000 and all(0 < a <= 10 for a in aa)): raise ValueError("Out of bounds")
    digest = hashlib.sha256(json.dumps(job, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    path = RESULTS / (jid + ".json")
    state = json.loads(path.read_text()) if path.exists() else {"job":job,"input_sha256":digest,"rows":[],"complete":False}
    if state["input_sha256"] != digest or state["job"] != job: raise ValueError("Job ID reused")
    def row(a):
        u = (a/ac)**3
        return {"a":a,"retained_fraction":math.exp(eps*math.expm1(-u)),"w_eff":eps*u*math.exp(-u)}
    if len(state["rows"]) > len(aa) or any(old != row(a) for old,a in zip(state["rows"],aa)): raise ValueError("Checkpoint mismatch")
    # A bounded batch; the next dispatch resumes from the verified prefix.
    for a in aa[len(state["rows"]):len(state["rows"])+1000]:
        state["rows"].append(row(a))
    state["complete"] = len(state["rows"]) == len(aa)
    state["scope"] = "Background identity only; not a growth or likelihood calculation."
    atomic(path,state)
    if json.loads(path.read_text()) != state: raise RuntimeError("Readback mismatch")
    print(f"{jid}: {len(state['rows'])}/{len(aa)} rows; complete={state['complete']}")
if __name__ == "__main__": main()
