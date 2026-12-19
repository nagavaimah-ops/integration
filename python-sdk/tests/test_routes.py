"""Every /v1 path this SDK calls must be a route the escrow server registers (monorepo check)."""
import os, re, glob, pytest
HERE = os.path.dirname(__file__)
SRV = os.path.join(HERE, "..", "..", "..", "services", "escrow", "src", "server.ts")

def _escrow_src(srv_path):
    """server.ts plus the route modules it mounts (lib/*-routes.ts, e.g. growth-routes.ts; 2026-11-14)."""
    import glob as _g
    parts = [open(srv_path, encoding="utf-8").read()]
    for f in sorted(_g.glob(os.path.join(os.path.dirname(srv_path), "lib", "*-routes.ts"))):
        parts.append(open(f, encoding="utf-8").read())
    return "\n".join(parts)
PKG = os.path.join(HERE, "..", "synmerco")
def _extract(s):
    out=set(); i=0
    while True:
        i=s.find("/v1/",i)
        if i<0: break
        j=i; d=0
        while j<len(s):
            c=s[j]
            if c=="{": d+=1
            elif c=="}": d-=1
            elif d==0 and c in "\"\'` \n\t),;": break
            j+=1
        p=re.sub(r"\{[^{}]*\}","X",s[i:j]); p=re.sub(r"\{[^{}]*\}","X",p).split("?")[0].rstrip("/.,")
        if re.fullmatch(r"/v1(/[A-Za-z0-9_.:\-X]+)*",p) and not p.endswith("X"): out.add(p)
        i=j
    return out
@pytest.mark.skipif(not os.path.exists(SRV), reason="escrow server source not present")
def test_every_sdk_path_is_served():
    srv=_escrow_src(SRV)
    pats=[re.compile("^"+re.sub(r":[A-Za-z_]+","[^/]+",re.escape(m.group(2)).replace(r"\:",":"))+"$")
          for m in re.finditer(r"app\.(get|post|put|patch|delete)\(\s*\'([^\']+)\'",srv)]
    # app.on('POST', ['/v1/a', '/v1/b'], ...) registers several paths at once
    for m in re.finditer(r"app\.on\(\s*'[A-Z]+'\s*,\s*\[([^\]]+)\]",srv):
        for q in re.findall(r"'([^']+)'",m.group(1)):
            pats.append(re.compile("^"+re.sub(r":[A-Za-z_]+","[^/]+",re.escape(q).replace(r"\:",":"))+"$"))
    paths=set()
    for f in glob.glob(os.path.join(PKG,"*.py")): paths|=_extract(open(f,encoding="utf-8").read())
    dead=sorted(p for p in paths if not any(x.match(p) for x in pats))
    assert not dead, f"SDK calls paths the server does not serve: {dead}"
    assert "/v1/api-keys/register" not in paths, "admin-only route used for bootstrap; use /v1/onboard"
