import argparse, hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def check(ok):
    if not ok: raise ValueError('source or manifest mismatch')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
check(sha(ROOT/'install.py')=='beb829b128a0eaf84ad3418881d168d0544c47318a73dc9f61e0fdd1b637f260')
import install
check(Path(install.__file__).resolve()==ROOT/'install.py')
PIN='9b37c53a387770a8873c0917cd91f58c14e5685ec1cc7ae9cc638d572471f7a4'
PHASES='encode condition prepare step1 step2 step3 step4 decode'.split()
def plan():
    check(sha(ROOT/'manifest.json')==PIN)
    m=json.loads((ROOT/'manifest.json').read_bytes())
    files=install.load(ROOT/'release.json',install.PIN)['files']
    check(files.keys()==m['artifacts'].keys())
    for k,v in files.items():
        check(all(v[x]==m['artifacts'][k][x] for x in ('bytes','sha256')))
    seen={}
    for phase in PHASES:
        p=ROOT/'dgl'/(phase+'.dgl')
        check(sha(p)==m['templates'][phase])
        new=[]
        for k in re.findall(r'@MODELS@/([^"]+)',p.read_text()):
            if k not in seen:
                seen[k]=files[k]
                new.append(k)
        yield phase,new,seen.copy()
    check(files.keys()==seen.keys())
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('mode',choices=['plan','verify','local','download'])
    a.add_argument('--through',choices=PHASES,default='decode')
    a.add_argument('--models',type=Path)
    a.add_argument('--parts',type=Path)
    o=a.parse_args()
    rows=list(plan())
    for phase,new,files in rows:
        print(phase,sum(v['bytes'] for v in files.values()),sum(len(v['parts']) for v in files.values()),*new)
        if phase==o.through: break
    if o.mode!='plan':
        if not o.models or (o.mode=='local')!=(o.parts is not None): a.error('specify --models and only for local specify --parts')
        if o.parts and (o.parts.is_symlink() or not o.parts.is_dir()): a.error('invalid part directory')
        install.install(o.models,{'files':files},o.parts,o.mode=='verify')
