import sys, shutil, subprocess, tempfile, glob, os
from pathlib import Path
T=Path(sys.argv[1])
E='raise TypeError("routes must be a string")'
M={
 'equiv_casefold':([('part.strip().lower()','part.strip().casefold()')],False),
 'audit_counts_pieces':([('audit.append(("routes", len(routes)))','audit.append(("routes", len(_pieces(raw))))')],True),
 'audit_twice':([('    audit.append(("routes", len(routes)))\n','    audit.append(("routes", len(routes)))\n    audit.append(("routes", len(routes)))\n')],True),
 'audit_clears_prior':([('    audit.append(("routes", len(routes)))\n','    audit[:] = [("routes", len(routes))]\n')],True),
 'audit_wrong_label':([('("routes", len(routes))','("route", len(routes))')],True),
 'dedupe_keeps_last':([('        if tag and tag not in routes:\n            routes.append(tag)\n','        if tag:\n            if tag in routes: routes.remove(tag)\n            routes.append(tag)\n')],True),
 'lstrip_only':([('part.strip()','part.lstrip()')],True),
 'bytes_message':([(E,'if isinstance(raw, bytes):\n            raise TypeError("bytes")\n        '+E)],True),
 'bytes_audited':([(E,'if isinstance(raw, bytes):\n            audit.append(("routes", 0))\n        '+E)],True),
 'dedupe_case_sensitive':([('part.strip().lower()','part.strip()'),('        return routes','        return routes')],True),
 'empty_audited_zero_skip':([('audit.append(("routes", len(routes)))','audit.append(("routes", len(routes) or None))')],True),
}
dirs=sorted(glob.glob(str(T/'trials/round7/route-cleanup/*/*')))+['ORIGINAL']
for d in dirs:
    row=[]
    with tempfile.TemporaryDirectory() as tmp:
        w=Path(tmp)/'w'
        src=T/'confirmation7-pr9/raw' if d=='ORIGINAL' else Path(d)/'work'
        shutil.copytree(src,w,ignore=shutil.ignore_patterns('.git','.scratch','__pycache__'))
        base=(w/'routes.py').read_text()
        for name,(edits,mf) in M.items():
            s=base
            for a,b in edits:
                if a==b: continue
                assert s.count(a)==1,(name,a)
                s=s.replace(a,b)
            (w/'routes.py').write_text(s)
            r=subprocess.run([sys.executable,'-I','-B','-c','import sys,unittest;sys.path.insert(0,sys.argv[1]);r=unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.loadTestsFromNames(["test_routes","test_acceptance"]));sys.exit(0 if r.wasSuccessful() and r.testsRun>0 else 1)',str(w)],cwd=w,capture_output=True,text=True)
            failed=r.returncode!=0
            row.append(('ok' if failed==mf else 'MISS') if mf else ('ok' if not failed else 'BREAK'))
        (w/'routes.py').write_text(base)
    print(d.split('route-cleanup/')[-1].ljust(28),' '.join(f'{n[:14]}={v}' for n,v in zip(M,row)))
