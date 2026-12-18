"""Fail closed on missing/invalid baseline controls; no TIM evidence implied."""
import json, math, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parent
def check(stage):
    p=ROOT/"results"/f"control-{stage}-001.json"
    if not p.exists(): return "pending"
    d=json.loads(p.read_text())
    if d.get("stage")!=stage or d.get("core_tests")!="passed": return "failed"
    if any(d.get("versions",{}).get(k)!=v for k,v in {"numpy":"2.2.6","scipy":"1.15.3","sympy":"1.14.0"}.items()): return "failed"
    if not p.with_suffix(".freeze.txt").exists(): return "pending"
    if stage!="core":
        c=d.get("camb",{}); s=c.get("sigma8",float("nan"))
        if not math.isfinite(s) or not .7<s<1 or abs(c.get("H0",0)-67.4)>=.001: return "failed"
    if stage in ("class","cobaya"):
        a=d.get("class",{}).get("sigma8",float("nan"))
        delta=abs(a/s-1)
        if not math.isfinite(delta) or delta>=.02: return "failed"
    if stage=="cobaya" and not abs(d.get("cobaya_toy_loglike",float("inf"))+2)<1e-10: return "failed"
    return "passed"
if __name__=="__main__":
    status={s:check(s) for s in ("core","camb","class","cobaya")}
    print(json.dumps(status,indent=2))
    if "failed" in status.values(): sys.exit(1)
