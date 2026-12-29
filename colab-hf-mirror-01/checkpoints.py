import argparse,hashlib,json,zipfile,os
from pathlib import Path
from stage import PHASES,PIN,install,check
OUT=['crossattn.npy vector.npy','concat.npy','sigmas.npy start.npy','step1.npy','step2.npy','step3.npy','step4.npy','frames.npy smoke.avi']
def digest(p):
    with install.plain(p) as f:return install.digest(f,os.fstat(f.fileno()).st_size)
def names(last):
    return [n for p,s in zip(PHASES[:PHASES.index(last)+1],OUT) for n in [p+'.json',p+'.log',p+'.dgl',*s.split()]]
def index(folder,last):
    paths=names(last)
    check(sum((folder/n).lstat().st_size for n in paths)<=512*1024**2)
    hashes={n:digest(folder/n) for n in paths}
    prev=None
    for p,s in zip(PHASES[:PHASES.index(last)+1],OUT):
        receipt=folder/(p+'.json')
        check(receipt.stat().st_size<=1048576)
        r=json.loads(receipt.read_bytes())
        if prev is None: identity=r['identity']
        check(identity and r['identity']==identity and r['phase']==p and r['previous']==prev)
        check(r['outputs']=={n:hashes[n] for n in s.split()} and r['log']==hashes[p+'.log'] and r['script']==hashes[p+'.dgl'])
        prev=hashes[p+'.json']
    return dict(schema=1,manifest=PIN,release=install.PIN,through=last,files=hashes)
def pack(folder,z,last):
    i=index(folder,last)
    with zipfile.ZipFile(z,'x',zipfile.ZIP_STORED) as a:
        for n,h in i['files'].items():
            with install.plain(folder/n) as f,a.open(n,'w') as out:
                d=hashlib.sha256()
                while b:=f.read(1048576):d.update(b);out.write(b)
                check(d.hexdigest()==h)
        a.writestr('index.json',json.dumps(i,sort_keys=True))
    return digest(z)
def restore(z,folder,pin):
    check(z.stat().st_size<513*1024**2 and digest(z)==pin)
    with zipfile.ZipFile(z) as a:
        check(len(a.namelist())==len(set(a.namelist())) and all(x.compress_type==0 and x.compress_size==x.file_size for x in a.infolist()))
        check(a.getinfo('index.json').file_size<65536)
        i=json.loads(a.read('index.json'))
        paths=names(i['through'])
        check(set(a.namelist())==set(paths+['index.json']) and sum(x.file_size for x in a.infolist())<513*1024**2)
        folder.mkdir(mode=0o700)
        for n in paths:
            with a.open(n) as f,(folder/n).open('xb') as out:
                while b:=f.read(1048576):out.write(b)
        check(index(folder,i['through'])==i)
    return 'verified archive only, pending original gates'
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('mode',choices=['pack','restore'])
    a.add_argument('folder',type=Path)
    a.add_argument('zip',type=Path)
    a.add_argument('through_or_sha')
    o=a.parse_args()
    print(pack(o.folder,o.zip,o.through_or_sha) if o.mode=='pack' else restore(o.zip,o.folder,o.through_or_sha))
