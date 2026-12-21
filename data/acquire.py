"""Acquire one explicitly reviewed, immutable observational data file.
Usage: python data/acquire.py LOCK.json OUTPUT_DIRECTORY
Lock: id, url, sha256, bytes, citation, license, release.
No automatic trust on first use; obtain hash via independent review.
"""
import hashlib, json, pathlib, re, sys, urllib.request, tempfile, os
from urllib.parse import urlsplit
HOSTS={"raw.githubusercontent.com","data.desi.lbl.gov","lambda.gsfc.nasa.gov","irsa.ipac.caltech.edu","pla.esac.esa.int"}
def main():
    lock=json.loads(pathlib.Path(sys.argv[1]).read_text())
    for key in ("id","url","sha256","bytes","citation","license","release"):
        if not lock.get(key): raise ValueError("Missing "+key)
    if not re.fullmatch(r"[a-zA-Z0-9_-]+",lock["id"]): raise ValueError("Invalid ID")
    if not re.fullmatch(r"[a-f0-9]{64}",lock["sha256"]): raise ValueError("Invalid SHA256")
    u=urlsplit(lock["url"])
    if u.scheme!="https" or u.hostname not in HOSTS or u.username or u.password: raise ValueError("Unapproved URL")
    if u.hostname=="raw.githubusercontent.com":
        parts=u.path.split("/")
        if len(parts)<5 or not all(parts[1:]) or not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}",parts[3]):
            raise ValueError("Require immutable commit and file path")
    n=lock["bytes"]
    if type(n)!=int or not 0<n<=100_000_000: raise ValueError("Byte cap")
    root=pathlib.Path(sys.argv[2]); root.mkdir(parents=True,exist_ok=True)
    target=root/lock["id"]
    fd, name=tempfile.mkstemp(prefix=lock["id"]+".",suffix=".partial",dir=root)
    os.close(fd)
    temp=pathlib.Path(name)
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): raise ValueError("Redirect requires review")
    try:
        with urllib.request.build_opener(NoRedirect).open(lock["url"],timeout=30) as r, temp.open("wb") as w:
            h=hashlib.sha256(); count=0
            while True:
                b=r.read(65536)
                if not b: break
                count+=len(b)
                if count>n: raise ValueError("Oversize")
                h.update(b); w.write(b)
        if count!=n or h.hexdigest()!=lock["sha256"]: raise ValueError("Integrity mismatch")
        publication="created"
        try:
            os.link(temp,target)
        except FileExistsError:
            publication="existing_verified"
            if target.is_symlink() or not target.is_file() or target.stat().st_size!=n:
                raise
            with target.open("rb") as existing:
                if hashlib.file_digest(existing,"sha256").hexdigest()!=lock["sha256"]:
                    raise
        print(json.dumps({"status":"integrity verified","receipt_schema":1,
                          "observed_sha256":h.hexdigest(),"observed_bytes":count,
                          "source_revision":parts[3] if u.hostname=="raw.githubusercontent.com" else None,
                          "publication":publication,"lock":lock}))
    finally:
        temp.unlink(missing_ok=True)
if __name__=="__main__": main()
