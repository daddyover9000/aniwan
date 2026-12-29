import json,hashlib,tempfile,subprocess as sp,sys,io,tarfile
from pathlib import Path
from unittest.mock import patch
import stage_high as stage
from verify_bundle import verify
from types import SimpleNamespace
import re
lock=json.load(open('ci/cuda.json'))
assert len(lock)==9 and sum(x['bytes'] for x in lock.values())==884660072
assert all(re.fullmatch('[a-f0-9]{64}',x['sha256']) and k==x['path'].split('/')[0] for k,x in lock.items())
with tempfile.TemporaryDirectory(dir='.') as t:
 d=Path(t);raw=b'0123456789';z=dict(path='high.gguf',revision='a'*40,repo='test/test',sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
 calls=[]
 def simulate(cmd):
  p=Path(cmd[cmd.index('-o')+1]);calls.append(cmd)
  with p.open('ab') as f:f.write(raw[:4] if len(calls)==1 else raw[4:])
  return SimpleNamespace(returncode=18 if len(calls)==1 else 0)
 with patch.object(stage,'reserve'),patch.object(stage.time,'sleep'),patch.object(stage.sp,'run',simulate):
  assert stage.fetch(d,z).read_bytes()==raw and len(calls)==2
  assert stage.fetch(d,z).read_bytes()==raw and len(calls)==2
  try:stage.fetch(d,dict(z,sha256='b'*64))
  except ValueError:pass
  else:raise AssertionError()
  with patch.object(stage.sp,'run',return_value=SimpleNamespace(returncode=28)) as retry:
   try:stage.fetch(d,dict(z,path='other.gguf'))
   except ValueError:assert retry.call_count==3
   else:raise AssertionError()
 with patch.object(stage.shutil,'disk_usage',return_value=SimpleNamespace(total=112*1024**3,free=24*1024**3)):
  try:stage.reserve(d,1)
  except ValueError:pass
  else:raise AssertionError()
 a=d/'bad.tar.gz'
 with tarfile.open(a,'w:gz') as f:f.addfile(tarfile.TarInfo('bundle/../escape'))
 for digest in ['0'*64,stage.sha(a)]:
  try:verify(a,digest,'a'*40,d/'new')
  except ValueError:pass
  else:raise AssertionError()
 for arch in ['75','89']:
  f=d/'flags';f.write_text(json.dumps([dict(file='a.cu',command='nvcc -arch=sm_'+arch)]))
  assert (sp.run([sys.executable,'ci/inspect_flags.py',f],capture_output=True).returncode==0)==(arch=='75')
print('CUDA lock, SM75 gate, retry ceiling, resume, cache, digest, disk and archive rejection passed')
with tempfile.TemporaryDirectory(dir='.') as t:
 d=Path(t);b=d/'bundle';b.mkdir();(b/'bin').mkdir();(b/'lib').mkdir()
 for n in ['bin/rows','bin/sd-cli','lib/libcudart.so.13','lib/libcublas.so.13','lib/libcublasLt.so.13']:(b/n).write_bytes(b'fixture-only')
 (b/'provenance.txt').write_text('workflow='+'a'*40+'\nsd='+stage.read(stage.M)['engine']['sd']+'\nggml='+stage.read(stage.M)['engine']['ggml']+'\n')
 sums=''.join(stage.sha(p)+'  '+str(p.relative_to(b))+'\n' for p in b.rglob('*') if p.is_file())
 (b/'SHA256SUMS').write_text(sums)
 tar=d/'test.tar.gz'
 with tarfile.open(tar,'w:gz') as f:f.add(b,arcname='bundle')
 verify(tar,stage.sha(tar),'a'*40,d/'verified')
