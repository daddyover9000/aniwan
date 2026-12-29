"""Install only inert verified model files. Python 3.9+, standard library."""
import argparse,contextlib,fcntl,hashlib,json,os,re,shutil,stat,sys,time,urllib.request,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN='f1f7179ee3e3adc96f75c64dc51fc2cd0bb67e7ca871163ec03c85c00b527701'
REPO='daddyover9000/aniwan'
TAG='aniwan-v0.1.0-preview.1'
BLOCK=1048576
def check(ok,msg):
 if not ok:raise ValueError(msg)
def load(path,pin):
 raw=path.read_bytes();check(hashlib.sha256(raw).hexdigest()==pin,'manifest checksum')
 m=json.loads(raw)
 check((m['schema'],m['repository'],m['tag'])==(1,REPO,TAG),'unrecognized release')
 for name,row in m['files'].items():
  check(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*\.(gguf|safetensors)',name),'unsafe name')
  check(row['parts'] and sum(x['bytes'] for x in row['parts'])==row['bytes'],'part sizes')
  for i,x in enumerate(row['parts'],1):
   check(x['name']==name+'.part%03d'%i and 0<x['bytes']<2**31,'invalid part')
  for x in [row]+row['parts']:check(re.fullmatch('[a-f0-9]{64}',x['sha256']),'checksum format')
 return m
def plain(p,create=False):
 fd=os.open(p,os.O_NOFOLLOW|os.O_NONBLOCK|(os.O_CREAT|os.O_RDWR if create else os.O_RDONLY),0o600)
 s=os.fstat(fd)
 if not stat.S_ISREG(s.st_mode) or (create and s.st_nlink!=1):
  os.close(fd);raise ValueError('unsafe file')
 return os.fdopen(fd,'r+b' if create else 'rb',buffering=0)
def digest(f,n):
 h=hashlib.sha256()
 while n:
  b=f.read(min(BLOCK,n));check(b,'short file');h.update(b);n-=len(b)
 return h.hexdigest()
class Redirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,url):
  u=urllib.parse.urlsplit(url)
  check(u.scheme=='https' and not u.username and not u.password and u.port in (None,443) and u.hostname in ('github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'),'unexpected redirect')
  return super().redirect_request(req,fp,code,msg,headers,url)
def fetch(row,offset):
 url='https://github.com/'+REPO+'/releases/download/'+TAG+'/'+row['name']
 req=urllib.request.Request(url,headers={'Range':'bytes=%d-'%offset,'Accept-Encoding':'identity'})
 response=urllib.request.build_opener(Redirect()).open(req,timeout=45)
 try:
  check(response.status==206 or (not offset and response.status==200),'range unsupported, partial preserved')
  if response.status==206:check(response.headers.get('Content-Range')==f"bytes {offset}-{row['bytes']-1}/{row['bytes']}",'wrong range')
  check(int(response.headers.get('Content-Length','-1'))==row['bytes']-offset,'wrong response size')
  return response
 except BaseException:response.close();raise
def fill(f,start,row,parts):
 end=start+row['bytes']
 for attempt in range(3):
  f.seek(0,2);pos=f.tell()
  if pos>=end:break
  try:
   if parts is None:r=fetch(row,pos-start)
   else:
    r=plain(parts/row['name'])
    if os.fstat(r.fileno()).st_size!=row['bytes']:r.close();raise ValueError('part length')
    r.seek(pos-start)
   with r:
    while pos<end:
     b=r.read(min(BLOCK,end-pos))
     if not b:raise OSError('interrupted')
     check(f.write(b)==len(b),'short write');pos+=len(b)
    check(not r.read(1),'extra bytes')
   os.fsync(f.fileno());break
  except OSError:
   if parts is not None or attempt==2:raise
   time.sleep(2**attempt)
 f.seek(start)
 if digest(f,row['bytes'])!=row['sha256']:
  f.truncate(start);os.fsync(f.fileno());raise ValueError('bad part, discarded only unverified installer suffix')
def install(folder,m,parts=None,verify=False):
 folder=Path(folder);check(not folder.is_symlink(),'destination symlink')
 if not verify:folder.mkdir(exist_ok=True)
 check(folder.is_dir(),'missing directory')
 fd=os.open(folder,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
  for name,row in m['files'].items():
   final=folder/name;tmp=folder/(name+'.aniwan-incomplete')
   if os.path.lexists(final):
    with plain(final) as f:check(os.fstat(f.fileno()).st_size==row['bytes'] and digest(f,row['bytes'])==row['sha256'],'existing file mismatch '+name)
   else:
    check(not verify,'missing '+name)
    with plain(tmp,True) as f:
     size=os.fstat(f.fileno()).st_size;check(size<=row['bytes'],'oversize partial')
     d=shutil.disk_usage(folder);check(d.free>=row['bytes']-size+d.total//5,'keep 20% free disk')
     start=0
     for x in row['parts']:
      fill(f,start,x,parts);start+=x['bytes'];print('checked',x['name'],flush=True)
     f.seek(0);check(digest(f,start)==row['sha256'] and not f.read(1),'joined digest')
     os.fsync(f.fileno());check(os.path.samestat(os.fstat(f.fileno()),tmp.lstat()),'partial changed')
     os.link(tmp,final,follow_symlinks=False);os.fsync(fd);tmp.unlink();os.fsync(fd)
   print('verified',name,flush=True)
 finally:os.close(fd)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('destination',type=Path)
 group=ap.add_mutually_exclusive_group();group.add_argument('--parts',type=Path);group.add_argument('--verify',action='store_true');group.add_argument('--plan',action='store_true')
 a=ap.parse_args();m=load(ROOT/'release.json',PIN)
 if a.plan:print(len(m['files']),'files',sum(z['bytes'] for z in m['files'].values()),'bytes');return
 install(a.destination,m,a.parts,a.verify)
if __name__=='__main__':
 try:main()
 except Exception as exc:sys.exit('Held: '+(str(exc) if isinstance(exc,ValueError) else type(exc).__name__))
