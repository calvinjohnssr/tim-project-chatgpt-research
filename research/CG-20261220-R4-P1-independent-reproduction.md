# R4-P1 independent numerical reproduction — 2026-12-20

Input: calvinjohnssr/tim-project/ai/reference/r4-p1-frozen-package/data/sparc_3gal.csv
SHA-256 e515ba7b6985511dcc32b56007161ae46337366be6534f8da649429b47199b30. All eight manifest-listed package files independently hashed and matched. The original upstream catalogue was not retained; the 404 artefact is not data. No independent upstream comparison claimed.

Executed in JavaScript from the frozen CSV, independently implementing the stated RAR equation with expm1 for numerical stability. The following is the calculation core used (csv.data is the fetched and hash-verified UTF-8 CSV). No publisher calculation code was executed.

```js
let rows=csv.data.split(/\r?\n/).filter(x=>x.trim()&&!x.startsWith("#")).map(x=>{let [id,...v]=x.split(",");return {id,v:v.map(Number)}});
function rms(id,D=14.1,ud=.5,ub=.7,g0=1.2e-10){
 let a=rows.filter(x=>x.id===id);let ss=0;
 for(let {v:[d,R,obs,err,gas,disk,bul]} of a){
  let scale=id==="NGC2841"?D/d:1;
  let r=R*scale*3.0856775814913673e19;
  let gbar=(gas*Math.abs(gas)+ud*disk**2+ub*bul**2)*scale*1e6/r;
  let g=gbar/(-Math.expm1(-Math.sqrt(gbar/g0)));
  ss+=(Math.sqrt(g*r)/1000-obs)**2
 }
 return {id,n:a.length,rms:Math.sqrt(ss/a.length)}
}
```

Executed calls and outputs:
- rms("DDO154"): N=12, 4.432681758980013 km/s.
- rms("NGC3198"): N=43, 10.905401879573082 km/s.
- rms("NGC2841"): N=50, 55.50775007231857 km/s.
- rms("NGC2841",14.1,.5,.7,1.44e-10): 48.44656585840198 km/s.
- rms("NGC2841",21): 8.838311563694436 km/s.
- rms("NGC2841",15.5,.81,.93): 9.28137819329171 km/s.

All six agree at filed precision. Fiducial absolute differences <2e-14 km/s. Targets previously disclosed, so not blinded. Reproduction of filed analysis, not validation of theory. NGC2841 adverse residual preserved. Staging HTML not accessible; no browser, boundary or upstream comparison acceptance claimed.

CG-DEV-003: independently retrieved actual nested frozen package; manifest SHA-256 eb4359ba42da43a44eb12a395dbb0660cbe48eee81582a60edf91027db671e2a; all 16 listed files matched. Actual frozen data SHA-256 7e65e7396e53ee3a15ac977bf49956d34ae3973f6202cf17448f1970cbc16175 matches manifest (distinct from earlier pinned repository file). Recomputed 51 versions, 30 with tally dictionaries, 779=219+262+159+137+1+1. Formal Implementation B and fixture suite not completed. No Implementation A logic or results inspected.
