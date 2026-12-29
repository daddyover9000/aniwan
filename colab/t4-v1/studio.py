"""One isolated Linux/T4 qualification stage. No downloads or upload."""
import hashlib,os,sys,json,re,shutil,time,subprocess as sp,signal,fcntl
from pathlib import Path
BASE=Path(__file__).resolve().parent
M=BASE/'manifest.json'
def read(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def need(x,s):
 if not x:raise ValueError(s)
def route(sm,vram,host,disk,total):
 return sm==75 and vram>=13312 and host>=8192 and total>=disk>=8192 and disk>total//5
def render(s,models,job,prompt):
 for p in (models,job):need(re.fullmatch(r'/[A-Za-z0-9_./ -]+',str(p)),'unsafe directory')
 need(0<len(prompt)<=8192 and all(ord(c)>=32 and c not in '"\\' for c in prompt),'prompt contains unsupported quoting or control character')
 return s.replace('@MODELS@',str(models)).replace('@RUN@',str(job)).replace('@PROMPT@',json.dumps(prompt,ensure_ascii=False))
def sample(job):
 vals=sp.check_output(['nvidia-smi','--query-gpu=compute_cap,memory.free,memory.total','--format=csv,noheader,nounits'],text=True,timeout=3).strip().splitlines()
 need(len(vals)==1,'single GPU required')
 cap,free,total=vals[0].split(',');v=int(free);t=int(total)
 host=int(re.search(r'MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text())[1])//1024
 cg=Path('/sys/fs/cgroup');limit=(cg/'memory.max').read_text().strip()
 if limit!='max':host=min(host,(int(limit)-int((cg/'memory.current').read_text()))//1048576)
 d=shutil.disk_usage(job)
 return [int(cap.strip().replace('.','')),v,host,d.free//1048576,d.total//1048576,t]
def commit(path,data):
 tmp=path.with_suffix('.part')
 with tmp.open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
 os.rename(tmp,path);fd=os.open(path.parent,os.O_RDONLY);os.fsync(fd);os.close(fd)
def run(models,job):
 import numpy as np
 from PIL import Image
 m=read(M);cli=BASE/'build-t4/bin/sd-cli'
 need(sys.platform=='linux' and sha(cli)==(BASE/'build-t4/cli.sha256').read_text().split()[0],'build')
 prompt=(job/'prompt.txt').read_text().strip();pic=job/'first-frame.png'
 with Image.open(pic) as im:need(im.format=='PNG' and im.size==(512,640) and im.mode=='RGB','native RGB reference');im.verify()
 identity=[sha(M),sha(cli),sha(pic),sha(job/'prompt.txt')]
 outputs={'encode':['crossattn','vector'],'condition':['concat'],'prepare':['sigmas','start'],**{f'step{i}':[f'step{i}'] for i in range(1,5)},'decode':['frames','smoke.avi']}
 shapes={'crossattn':(1,512,4096),'vector':(512,),'concat':(1,20,5,80,64),'sigmas':(5,),'frames':(17,640,512,3)}
 previous=None
 for phase,names in outputs.items():
  template=BASE/'dgl'/(phase+'.dgl');need(sha(template)==m['templates'][phase],'template')
  body=render(template.read_text(),models,job,prompt)
  files=[job/(n if n.endswith('.avi') else n+'.npy') for n in names]
  receipt=job/(phase+'.json')
  if receipt.exists():
   r=read(receipt);need(r['identity']==identity and r['previous']==previous and r['outputs']=={p.name:sha(p) for p in files},'checkpoint mismatch')
   previous=sha(receipt);continue
  need(not any(p.exists() for p in files),'uncommitted output, preserve and inspect')
  for n,z in m['artifacts'].items():
   if '@MODELS@/'+n not in template.read_text():continue
   p=models/n;need(not p.is_symlink() and p.stat().st_size==z['bytes'] and sha(p)==z['sha256'],n)
  script=job/(phase+'.dgl')
  with script.open('x') as f:f.write(body)
  cmd=[str(cli),'-M','dgl','--script',str(script),'--run-once','on','--backend','cuda0','--params-backend','disk','--mmap','--max-vram','cuda0=11','--max-ram','6','--disable-prefetch','--vae-tiling','--temporal-tiling','--threads','2','--lora-apply-mode','forward','-v']
  first=sample(job);need(route(*first[:5]),'admission')
  log=job/(phase+'.log');t=time.monotonic();minimum=first[:]
  with log.open('xb') as f:
   c=sp.Popen(cmd,cwd=job,stdout=f,stderr=sp.STDOUT,start_new_session=True)
   try:
    while c.poll() is None:
     x=sample(job);minimum=list(map(min,minimum,x))
     need(x[0]==75 and x[1]>=1024 and x[2]>=1536 and x[3]>x[4]//5 and time.monotonic()-t<5400 and not (job/'STOP').exists(),'resource hold')
     time.sleep(.35)
   finally:
    if c.poll() is None:os.killpg(c.pid,signal.SIGKILL);c.wait()
  need(c.returncode==0,'native stage failed')
  if phase.startswith('step'):
   lines=log.read_text(errors='replace').splitlines()
   for n in m['artifacts']:
    if n.endswith('.safetensors') and n in body:need(any(n in line and re.search(r'1200\s*/\s*1200',line) for line in lines),'adapter coverage')
  for n,p in zip(names,files):
   need(p.stat().st_size>0 and not p.is_symlink(),'empty output')
   if n.endswith('.avi'):continue
   a=np.load(p,mmap_mode='r',allow_pickle=False)
   need(a.shape==shapes.get(n,(1,16,5,80,64)) and a.dtype==('uint8' if n=='frames' else '<f4') and a.flags.c_contiguous and np.isfinite(a).all(),'tensor layout')
   with p.open('rb') as f:os.fsync(f.fileno())
  commit(receipt,dict(phase=phase,identity=identity,previous=previous,script=sha(script),outputs={p.name:sha(p) for p in files},seconds=time.monotonic()-t,minimum=minimum,review='pending'))
  print(phase,'committed, review logs and GPU placement before next stage');return
 print('all stages committed, visual QA pending')
if __name__=='__main__':
 models,job=[Path(p).resolve(strict=True) for p in sys.argv[1:]]
 with Path('/tmp/alley-aniwan-t4.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);need(not (job/'STOP').exists(),'cancelled');run(models,job)
