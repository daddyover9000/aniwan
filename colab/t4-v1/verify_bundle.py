"""Accept only a tarball with a digest obtained independently from reviewed CI logs."""
import hashlib,sys,tarfile,os,re,shutil
from pathlib import Path
def verify(archive,digest,commit,dest):
 if not re.fullmatch('[0-9a-f]{64}',digest) or not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('expected digest and commit')
 with archive.open('rb') as f:
  h=hashlib.sha256()
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
  if h.hexdigest()!=digest:raise ValueError('archive mismatch')
  f.seek(0)
  with tarfile.open(fileobj=f,mode='r:gz') as tar:
   members=tar.getmembers()
   if sum(m.size for m in members)>4*1024**3:raise ValueError('size')
   for m in members:
    p=Path(m.name)
    if not p.parts or p.parts[0]!='bundle' or '..' in p.parts or not (m.isfile() or m.isdir()):raise ValueError('unsafe member')
   dest.mkdir()
   for m in members:
    output=dest/m.name
    if m.isdir():output.mkdir(parents=True,exist_ok=True);continue
    output.parent.mkdir(parents=True,exist_ok=True)
    with tar.extractfile(m) as src,output.open('xb') as dst:shutil.copyfileobj(src,dst,1048576)
    if output.stat().st_size!=m.size:raise ValueError('short member')
    output.chmod(0o755 if m.name in ('bundle/bin/rows','bundle/bin/sd-cli','bundle/smoke.sh') else 0o644)
 root=dest/'bundle'
 files={p.relative_to(root) for p in root.rglob('*') if p.is_file() and p!=root/'SHA256SUMS'}
 for line in (root/'SHA256SUMS').read_text().splitlines():
  digest,name=line.split('  ',1);rel=Path(name)
  if rel not in files:raise ValueError('unexpected checksum entry')
  h=hashlib.sha256()
  with (root/rel).open('rb') as f:
   for block in iter(lambda:f.read(1048576),b''):h.update(block)
  if h.hexdigest()!=digest:raise ValueError('member mismatch')
  files.remove(rel)
 if files:raise ValueError('unlisted files')
 lines=(root/'provenance.txt').read_text().splitlines()
 for value in ['workflow='+commit,'sd=3375dd827b4865bdf7a90c4226702913e4a48130','ggml=a40bdf1511f543cf722e34be2378e80351c90835']:
  if value not in lines:raise ValueError('wrong source')
 for n in ['bin/sd-cli','bin/rows','lib/libcublas.so.13','lib/libcublasLt.so.13','lib/libcudart.so.13']:
  if not (root/n).is_file():raise ValueError('missing '+n)
 print('verified, GPU smoke pending')
if __name__=='__main__':verify(Path(sys.argv[1]),sys.argv[2],sys.argv[3],Path(sys.argv[4]))
