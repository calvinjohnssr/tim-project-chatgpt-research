"""Staged scientific controls; not a fit to observations."""
import importlib.metadata as md
import json, math, pathlib, sys
import numpy as np
from scipy.integrate import quad
import sympy as sp
ROOT=pathlib.Path(__file__).resolve().parent
def main(stage):
    out={"stage":stage,"scope":"LCDM numerical control; no observational likelihood or evidence","versions":{}}
    for pkg in ["numpy","scipy","sympy"]: out["versions"][pkg]=md.version(pkg)
    assert abs(quad(lambda x:x*x,0,1)[0]-1/3)<1e-12
    x,n=sp.symbols("x n",positive=True)
    p=x**n
    assert sp.simplify(sp.diff(p,x)/(sp.diff(p,x)+2*x*sp.diff(p,x,2))-1/(2*n-1))==0
    out["core_tests"]="passed"
    # Matched massless-neutrino flat LCDM, linear spectra, fixed primordial amplitude.
    if stage in ("camb","class","cobaya"):
        import camb
        out["versions"]["camb"]=md.version("camb")
        pars=camb.CAMBparams()
        pars.set_cosmology(H0=67.4,ombh2=.02236,omch2=.1200,mnu=0,nnu=3.046,omk=0,tau=.054)
        pars.InitPower.set_params(As=2.1e-9,ns=.965)
        pars.set_matter_power(redshifts=[0.],kmax=2.)
        pars.NonLinear=camb.model.NonLinear_none
        res=camb.get_results(pars)
        out["camb"]={"sigma8":float(res.get_sigma8()[0]),"H0":float(res.hubble_parameter(0))}
        assert .7<out["camb"]["sigma8"]<1 and abs(out["camb"]["H0"]-67.4)<.001
    if stage in ("class","cobaya"):
        from classy import Class
        out["versions"]["classy"]=md.version("classy")
        c=Class()
        c.set({"h":.674,"omega_b":.02236,"omega_cdm":.1200,"N_ur":3.046,"N_ncdm":0,"A_s":2.1e-9,"n_s":.965,"tau_reio":.054,"output":"mPk","P_k_max_h/Mpc":2.0,"z_max_pk":0.})
        try:
            c.compute()
            out["class"]={"sigma8":float(c.sigma8()),"h":float(c.h())}
        finally:
            c.struct_cleanup(); c.empty()
        delta=abs(out["class"]["sigma8"]/out["camb"]["sigma8"]-1)
        out["relative_sigma8_difference"]=delta
        assert delta<.02, "Cross-code gate failed"
    if stage=="cobaya":
        from cobaya.model import get_model
        out["versions"]["cobaya"]=md.version("cobaya")
        def gaussian(x): return -.5*x*x
        model=get_model({"params":{"x":{"prior":{"min":-5,"max":5}}},"likelihood":{"toy":{"external":gaussian}}})
        v=float(model.loglikes({"x":2})[0][0])
        assert abs(v+2)<1e-10
        out["cobaya_toy_loglike"]=v
    path=ROOT/"results"/("control-"+stage+"-001.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps(out,indent=2))
if __name__=="__main__": main(sys.argv[1])
