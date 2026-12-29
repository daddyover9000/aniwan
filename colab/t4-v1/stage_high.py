"""Linux private model staging. No token, cache manager, or implicit download on import."""
from pathlib import Path
import argparse,fcntl,os,platform,re,shutil,subprocess as sp,time
from urllib.parse import quote
from studio import M,read,sha,need
from rebuild import main as rebuild
def valid(p,z):
 return p.is_file() and not p.is_symlink() and p.stat().st_size==z['bytes'] and sha(p)==z['sha256']
def reserve(folder,n):
 d=shutil.disk_usage(folder)
 need(d.free>=n+max(d.total//5,5*1024**3)+2*1024**3,'need more disk, preserve existing cache')
def fetch(folder,z):
 p=folder/Path(z['path']).name;part=p.with_name(p.name+'.part')
 need(re.fullmatch('[0-9a-f]{40}',z['revision'] or ''),'unversioned input')
 if p.exists():
  need(valid(p,z),'wrong existing source');return p
 need(not p.is_symlink() and not part.is_symlink(),'symlink')
 url='https://huggingface.co/'+z['repo']+'/resolve/'+z['revision']+'/'+quote(z['path'])
 for i in range(3):
  n=part.stat().st_size if part.exists() else 0
  need(n<=z['bytes'],'oversize partial')
  if n==z['bytes']:break
  reserve(folder,z['bytes']-n)
  rc=sp.run(['curl','-q','-fsSL','--proto','=https','--proto-redir','=https','--connect-timeout','20','--max-time','1800','--speed-limit','16384','--speed-time','90','--max-filesize',str(z['bytes']),'-C','-','-o',str(part),url]).returncode
  if rc==0:break
  if rc not in (5,6,7,16,18,22,28,35,52,55,56,92):raise RuntimeError('non-resumable transfer failure '+str(rc))
  if i<2:time.sleep(3*(i+1))
 need(valid(part,z),'partial or checksum mismatch, preserved for inspection')
 os.link(part,p);part.unlink();return p
def stage(folder,execute):
 m=read(M);target=folder/'high-candidate.gguf';z=m['artifacts'][target.name]
 inputs=[m['inputs'][k] for k in ('high-i2v','high-anime')]
 if target.exists():need(valid(target,z),'wrong target');print('already verified');return
 needed=z['bytes']
 for u in inputs:
  p=folder/Path(u['path']).name;part=p.with_name(p.name+'.part')
  if p.exists():need(valid(p,u),'wrong source')
  else:needed+=u['bytes']-(part.stat().st_size if part.exists() and part.stat().st_size<=u['bytes'] else 0)
 print('additional bytes',needed,'including output',z['bytes'],flush=True)
 reserve(folder,needed)
 if not execute:return
 need(platform.system()=='Linux' and platform.machine()=='x86_64','Linux worker only')
 need(Path(__file__).with_name('rows').is_file(),'verify build bundle first')
 for u in inputs:fetch(folder,u)
 reserve(folder,z['bytes']);rebuild(folder,'high','expert')
 print('high expert verified',z['sha256'])
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('folder',type=Path);a.add_argument('--execute',action='store_true');args=a.parse_args()
 with Path('/tmp/alley-aniwan-t4.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);stage(args.folder.resolve(strict=True),args.execute)
